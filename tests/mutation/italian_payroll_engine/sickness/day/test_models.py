"""The CCNL treatment of a sick day: per episode or cumulated.

A per-episode CCNL reads the relapse-chain index (comporto past
``max_duration_days``); a cumulated one counts the sickness of several
episodes (CCNL Federmeccanica, Sez. Quarta Titolo VI Art. 2: 122 full-pay
days, then 80%).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.comporto.models import ComportoWindow
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.integration.tier.models import SicknessTier
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory

_ZERO = Decimal(0)
_ONE = Decimal(1)
_HALF = Decimal("0.50")
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=_HALF)],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)
_PER_EPISODE = SicknessRules(
    carenza_integration_rate=_HALF,
    full_pay_integration_rate=_ONE,
    max_duration_days=10,
)
_CUMULATED = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    cumulation=SicknessCumulation(
        window_years=3,
        reset_after_days=61,
        reduced_integration_rate=Decimal("0.80"),
        bands=(
            SicknessSeniorityBand(
                seniority_months_from=0, full_pay_days=122, comporto_days=183
            ),
        ),
    ),
)
_WINDOW = ComportoWindow(seniority_months_from=0, window_months=24, comporto_days=300)
_EPISODE = SicknessEpisode("a", date(2026, 1, 1), date(2026, 5, 31))


def test_a_per_episode_ccnl_reads_the_index() -> None:
    """Day 11 of the relapse chain is past a 10-day comporto."""
    rules = SickPayRules(_INPS, inps_cover=True, ccnl=_PER_EPISODE)
    treatment = rules.treatment(_EPISODE, SicknessHistory())
    assert rules.cumulative(_EPISODE, SicknessHistory()) is None
    assert treatment(10, date(2026, 1, 10)) == CcnlDay(False, _ONE, _HALF)
    assert treatment(11, date(2026, 1, 11)).beyond_comporto


def test_a_cumulated_ccnl_counts_the_days() -> None:
    """From 1 January, 3 May is day 123 of the chain: 80%."""
    rules = SickPayRules(_INPS, inps_cover=True, ccnl=_CUMULATED)
    treatment = rules.treatment(_EPISODE, SicknessHistory())
    assert rules.cumulative(_EPISODE, SicknessHistory()) is not None
    assert treatment(1, date(2026, 5, 3)).rate == Decimal("0.80")


def test_day_bands_set_the_rate_by_the_day_of_the_episode() -> None:
    """Commercio Art. 187: 75% from day 4 to day 20, 100% from day 21."""
    ccnl = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        day_bands=(
            SicknessDayBand(day_from=4, day_until=21, integration_rate=Decimal("0.75")),
            SicknessDayBand(day_from=21, integration_rate=_ONE),
        ),
        max_duration_days=180,
    )
    rules = SickPayRules(_INPS, inps_cover=True, ccnl=ccnl)

    assert [rules.target_rate(i) for i in (2, 4, 20, 21, 180)] == [
        _ONE,
        Decimal("0.75"),
        Decimal("0.75"),
        _ONE,
        _ONE,
    ]


def test_a_holiday_is_due_on_an_unpaid_waiting_day() -> None:
    """Turismo arts. 127 c. 4 and 228 c. 5: the first day unpaid, a holiday paid.

    Thursday 1 to Friday 2 January: two days, so the first is the worker's.
    The holiday calendar decides which of the two days takes the whole target.
    """
    first, second = date(2026, 1, 1), date(2026, 1, 2)
    ccnl = _PER_EPISODE.model_copy(
        update={
            "carenza_first_day_min_days": 3,
            "holiday": SicknessHoliday(
                rate=_ONE, provenance=RuleProvenance(status=ProvenanceStatus.MISSING)
            ),
        }
    )
    rules = SickPayRules(_INPS, inps_cover=True, ccnl=ccnl, holidays=frozenset({first}))
    short = SicknessEpisode("a", first, second)

    on_holiday = rules.treatment(short, SicknessHistory())
    assert on_holiday(1, first).carenza_rate == _ONE
    assert on_holiday(2, second).carenza_rate == _HALF

    ordinary = replace(rules, holidays=frozenset({second})).treatment(
        short, SicknessHistory()
    )
    assert ordinary(1, first).carenza_rate == Decimal(0)
    assert ordinary(2, second).carenza_rate == _ONE


@pytest.mark.parametrize("window", [(), (_WINDOW,)], ids=["episode", "window"])
def test_calendar_months_of_one_sickness_not_of_a_relapse(
    window: tuple[ComportoWindow, ...],
) -> None:
    """Terme art. 44: day 181 from 9 January is paid, not after a relapse."""
    ccnl = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        tiers=(
            SicknessTier(month_from=7, integration_rate=_ZERO, calendar_months=True),
        ),
        max_duration_days=300,
        comporto_windows=window,
    )
    rules = SickPayRules(_INPS, inps_cover=True, ccnl=ccnl)
    first = SicknessEpisode("first", date(2026, 1, 9), date(2026, 2, 7))
    relapse = SicknessEpisode(
        "again", date(2026, 2, 9), date(2026, 12, 31), relapse_of="first"
    )
    whole = SicknessEpisode("whole", date(2026, 1, 9), date(2026, 12, 31))

    alone = rules.treatment(whole, SicknessHistory())
    chained = rules.treatment(relapse, SicknessHistory((first,)))

    assert alone(181, date(2026, 7, 8)).rate == _ONE
    assert alone(182, date(2026, 7, 9)).rate == _ZERO
    assert chained(180, date(2026, 7, 8)).rate == _ONE
    assert chained(181, date(2026, 7, 9)).rate == _ZERO
    if window:
        year = rules.year(relapse, SicknessHistory((first,)))
        assert year is not None
        assert year.offset == 30


def test_a_later_month_tier_wins_on_the_first_day_it_holds() -> None:
    """The second tier starts at day 31, although the first is still open."""
    ccnl = _PER_EPISODE.model_copy(
        update={
            "tiers": (
                SicknessTier(month_from=1, integration_rate=Decimal(".8")),
                SicknessTier(month_from=2, integration_rate=_HALF),
            ),
        }
    )
    rules = SickPayRules(_INPS, inps_cover=True, ccnl=ccnl)
    assert (rules.target_rate(30), rules.target_rate(31)) == (Decimal(".8"), _HALF)


@pytest.mark.parametrize(
    ("clause", "service", "waiting"),
    [(True, True, _ONE), (True, False, _HALF), (False, True, _HALF)],
)
def test_service_cause_requires_both_the_clause_and_the_fact(
    clause: bool, service: bool, waiting: Decimal
) -> None:
    """Only a covered service-related illness turns half pay into full pay."""
    ccnl = _PER_EPISODE.model_copy(update={"service_cause_full_pay": clause})
    rules = SickPayRules(_INPS, inps_cover=True, ccnl=ccnl)
    episode = replace(_EPISODE, service_cause=service)
    assert (
        rules.treatment(episode, SicknessHistory())(1, episode.started_on).carenza_rate
        == waiting
    )


def test_fixed_term_cumulation_receives_the_stated_dates_and_duration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A six-month term uses 180 conventional days and the known June certificate."""
    cumulation = _CUMULATED.cumulation
    assert cumulation is not None
    proportion = Mock(return_value=cumulation)
    paid_period = Mock(return_value=cumulation)
    monkeypatch.setattr(SicknessCumulation, "in_proportion", proportion)
    monkeypatch.setattr(SicknessCumulation, "for_paid_period", paid_period)
    worker = SicknessWorker(fixed_term=True, contract_months=6)
    rules = SickPayRules(
        _INPS, inps_cover=True, ccnl=_CUMULATED, worker=worker, fixed_term=True
    )
    episode = replace(_EPISODE, prior_worked_days=51, certified_until=date(2026, 6, 5))
    assert rules.cumulative(episode, SicknessHistory()) is not None
    proportion.assert_called_once_with(6)
    paid_period.assert_called_once_with(
        51, date(2026, 1, 1), date(2026, 6, 5), contract_days=180
    )
