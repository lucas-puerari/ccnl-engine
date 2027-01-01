"""Whole-day and boundary oracles for the yearly sickness treatment."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay, SicknessWorker
from italian_payroll_engine.sickness.cumulation.year import rules as year_rules
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.integration.condition.models import CarenzaByEvent
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_ONE = Decimal(1)


def _tessile() -> SicknessRules:
    ccnl = load_ccnl("tessile-smi")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.sickness_rules is not None
    return ccnl.work_rules.sickness_rules


def test_fixed_term_months_price_the_whole_day() -> None:
    """One-month fixed term allows 30 days: day 1 pays 100% and is kept."""
    rules = _tessile()
    first = date(2026, 1, 1)
    treatment = YearTreatment(
        rules,
        SicknessEpisode("one", first, first),
        (),
        SicknessWorker(fixed_term=True, contract_months=1),
        lambda _: _ONE,
    )
    assert treatment.day(1, first) == CcnlDay(
        beyond_comporto=False, rate=_ONE, carenza_rate=_ONE
    )


@pytest.mark.parametrize(
    ("ordinary", "count", "vertical", "beyond"),
    [
        (False, 30, None, False),
        (False, 31, None, True),
        (True, 30, None, True),
        (True, 30, False, False),
        (False, 30, True, True),
    ],
)
def test_day_combines_fixed_term_cap_then_applies_the_vertical_override(
    ordinary: bool,
    count: int,
    vertical: bool | None,
    beyond: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Day 30 is included; the vertical schedule can override either result."""
    day = date(2026, 1, 1)
    treatment = YearTreatment(
        _tessile(),
        SicknessEpisode("one", day, day),
        (),
        SicknessWorker(fixed_term=True, contract_months=1),
        lambda _: _ONE,
    )
    schedule = Mock(return_value=vertical)
    monkeypatch.setattr(YearTreatment, "_beyond", Mock(return_value=ordinary))
    monkeypatch.setattr(YearTreatment, "days_from", Mock(return_value=count))
    monkeypatch.setattr(year_rules, "vertical_beyond", schedule)

    assert treatment.day(1, day).beyond_comporto is beyond
    schedule.assert_called_once_with(treatment, day)


def test_fixed_term_error_has_all_its_context() -> None:
    """No planned months cannot price the one-day episode; name the missing fact."""
    first = date(2026, 1, 1)
    treatment = YearTreatment(
        _tessile(),
        SicknessEpisode("one", first, first),
        (),
        SicknessWorker(fixed_term=True),
        lambda _: _ONE,
    )
    with pytest.raises(MissingRequiredFactError) as raised:
        treatment.day(1, first)
    error = raised.value
    assert (str(error), error.code, error.feature, error.remediation) == (
        "state FixedTerm.planned_months for the sickness limit",
        "missing_required_fact",
        "sickness",
        "State the planned length of the contract in months.",
    )


@pytest.mark.parametrize(("index", "rate"), [(1, "0.8"), (2, "0.6"), (3, "0.4")])
def test_waiting_days_have_distinct_whole_day_rates(index: int, rate: str) -> None:
    """Third event: carenza days 1/2/3 pay 80/60/40 cents per euro."""
    rules = _tessile().model_copy(
        update={
            "carenza_by_event": CarenzaByEvent(
                from_event=2,
                rates=(Decimal("0.9"),),
                day_rates=(Decimal("0.8"), Decimal("0.6"), Decimal("0.4")),
            ),
            "carenza_integration_rate": _ONE,
        }
    )
    first = date(2026, 1, 5)
    treatment = YearTreatment(
        rules,
        SicknessEpisode("one", first, date(2026, 1, 7), short_absence_exempt=False),
        (
            SicknessEpisode(
                "prior1", date(2026, 1, 1), date(2026, 1, 1), short_absence_exempt=False
            ),
            SicknessEpisode(
                "prior2", date(2026, 1, 3), date(2026, 1, 3), short_absence_exempt=False
            ),
        ),
        SicknessWorker(),
        lambda _: _ONE,
    )
    day = date.fromordinal(first.toordinal() + index - 1)
    assert treatment.day(index, day) == CcnlDay(
        beyond_comporto=False, rate=_ONE, carenza_rate=Decimal(rate)
    )


@pytest.mark.parametrize(
    ("excluded", "remaining"),
    [(date(2026, 1, 5), 1), (date(2026, 1, 6), 1)],
)
def test_excluded_day_at_either_edge_is_not_counted(
    excluded: date, remaining: int
) -> None:
    """Two sick days minus the excluded first or last day leave exactly one."""
    rules = _tessile().model_copy(update={"excluded_treatment_days": True})
    episode = SicknessEpisode(
        "two",
        date(2026, 1, 5),
        date(2026, 1, 6),
        excluded_comporto_days=(excluded,),
    )
    treatment = YearTreatment(rules, episode, (), SicknessWorker(), lambda _: _ONE)
    assert treatment.days_from(date(2026, 1, 5), date(2026, 1, 6)) == remaining


def test_doubled_short_events_add_days_to_the_window() -> None:
    """Twelfth one-day short event counts twice: 12 recorded plus 1 = 13."""
    ccnl = load_ccnl("igiene-ambientale-utilitalia")
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.sickness_rules
    assert rules is not None
    assert rules.short_absence_deductions is not None
    earlier = tuple(
        SicknessEpisode(str(n), date(2026, 1, n), date(2026, 1, n))
        for n in range(1, 12)
    )
    episode = SicknessEpisode("last", date(2026, 1, 12), date(2026, 1, 12))
    treatment = YearTreatment(rules, episode, earlier, SicknessWorker(), lambda _: _ONE)
    window = treatment.window
    assert window is not None
    assert treatment.window_days(window, episode.started_on) == 13
