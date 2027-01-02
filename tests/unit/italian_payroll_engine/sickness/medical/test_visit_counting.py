"""Direct checks of the opt-in rolling appointment history and hourly pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, localcontext
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.allocation.rules import processing_order
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.handlers import _span
from italian_payroll_engine.sickness.medical import services
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
from italian_payroll_engine.sickness.medical.rules import split_visit_days
from italian_payroll_engine.sickness.medical.validators import (
    check_medical_visit_overlap,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.sickness.day.models import SickPayRules

_DAY = date(2026, 3, 10)
_NEXT = date(2026, 3, 11)
_VISIT = MedicalVisitEvent(_DAY, hours=Decimal(3), used_hours=Decimal(0))
_SICK = SicknessEpisode("sick", _NEXT, _NEXT)


def test_only_completed_visit_days_within_inclusive_dates() -> None:
    """The dated remainder is pooled, but neither outside date contributes."""
    visits = [
        SicknessEpisode(str(i), day, day, medical_visit_hours=Decimal(hours))
        for i, (day, hours) in enumerate([
            (date(2026, 3, 9), "8"),
            (_DAY, "3.5"),
            (_NEXT, "8.5"),
            (date(2026, 3, 12), "7"),
        ])
    ]
    illness = SicknessEpisode("ill", date(2026, 3, 8), date(2026, 3, 8))
    records = [illness, *visits]
    assert split_visit_days(records, _DAY, _NEXT, None) == (records, 0)
    assert split_visit_days(records, _DAY, _NEXT, Decimal(6)) == ([illness], 2)


def test_a_near_complete_visit_day_is_not_rounded_up() -> None:
    """5.99 hours contains one complete three-hour day, not two."""
    visit = SicknessEpisode("almost", _DAY, _DAY, medical_visit_hours=Decimal("5.99"))
    with localcontext(prec=3):
        assert split_visit_days([visit], _DAY, _DAY, Decimal(3)) == ([], 1)


def test_only_opted_in_appointments_reorder_and_reject_overlap() -> None:
    """An earlier visit must reach the history before a later sickness."""
    assert [i for i, _ in processing_order((_SICK, _VISIT))] == [0, 1]
    assert [i for i, _ in processing_order((_SICK, _VISIT), count_visits=True)] == [
        1,
        0,
    ]
    check_medical_visit_overlap((_SICK, _VISIT), count_hours=True)
    with pytest.raises(InvalidInputError, match="overlaps another absence"):
        check_medical_visit_overlap((_VISIT, _VISIT), count_hours=True)


@pytest.mark.parametrize("hours", [Decimal(0), Decimal(-1), Decimal(3)])
def test_visit_history_record_requires_positive_hours_on_one_date(
    hours: Decimal,
) -> None:
    """Neither negative measures nor a medical visit span is historical credit."""
    with pytest.raises(InvalidInputError, match=r"medical_visit_hours|single date"):
        SicknessEpisode("visit", _DAY, _NEXT, medical_visit_hours=hours)


def _base(*_args: object, **_kwargs: object) -> SimpleNamespace:
    return SimpleNamespace(rate=Decimal(18))


def _ctx(employed: tuple[date, date] | None) -> _EventHandlerCtx:
    return cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            sickness=SicknessTerms(employed=employed),
            hourly=SimpleNamespace(base=_base),
        ),
    )


def _rules(rate: Decimal, past: bool) -> SickPayRules:
    return cast(
        "SickPayRules",
        SimpleNamespace(
            cumulative=lambda *_: SimpleNamespace(
                day=lambda *_: CcnlDay(past, rate, rate)
            )
        ),
    )


@pytest.mark.parametrize(
    ("rate", "past", "deduction"),
    [("1", False, None), ("0.9", False, "1.8"), ("0.5", False, "9"), ("1", True, "18")],
)
def test_hourly_visit_effect_posts_only_the_unpaid_share(
    monkeypatch: pytest.MonkeyPatch, rate: str, past: bool, deduction: str | None
) -> None:
    """A visit beyond protection receives zero; full pay needs no posting."""
    ctx = _ctx((_DAY, _DAY))
    base = Mock(return_value=SimpleNamespace(rate=Decimal(18)))
    monkeypatch.setattr(ctx.hourly, "base", base)
    original_decision = CalculationDecision(
        capability="absence",
        status=CalculationStatus.FINAL,
        reason_code="hourly_rate",
        rule="fixture/absence",
        rule_version="1",
    )
    withheld = Mock(return_value=EventEffect(decisions=[original_decision]))
    monkeypatch.setattr(services, "_handle_absence", withheld)
    rules = _rules(Decimal(rate), past)
    band = Mock(return_value=CcnlDay(past, Decimal(rate), Decimal(rate)))
    cumulative = Mock(return_value=SimpleNamespace(day=band))
    monkeypatch.setattr(rules, "cumulative", cumulative)
    result = services.hourly_visit_effect(_VISIT, ctx, rules)
    probe = SicknessEpisode("visit_2026-03-10", _DAY, _DAY)
    cumulative.assert_called_once_with(probe, ctx.sickness.history)
    band.assert_called_once_with(1, _DAY)
    if deduction is None:
        withheld.assert_not_called()
        base.assert_not_called()
    else:
        withheld.assert_called_once()
        event, called = withheld.call_args.args
        assert called is ctx
        assert (event.event_date, event.hours, event.hourly_rate) == (
            _DAY,
            Decimal(3),
            Decimal(deduction),
        )
        assert (event.suspends_accrual, event.no_pay_due) == (False, False)
        base.assert_called_once_with(
            _DAY,
            "MedicalVisitEvent.hours",
            "sickness",
            HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
            excluded=(),
        )
    assert not result.decisions
    assert result.sickness_episode == SicknessEpisode(
        "visit_2026-03-10", _DAY, _DAY, medical_visit_hours=Decimal(3)
    )


@pytest.mark.parametrize(
    "employed", [None, (_NEXT, _NEXT), (date(2026, 3, 9), date(2026, 3, 9))]
)
def test_hourly_visit_requires_employment(employed: tuple[date, date] | None) -> None:
    """Report a date outside employment rather than posting sick pay."""
    with pytest.raises(InvalidInputError) as caught:
        services.hourly_visit_effect(_VISIT, _ctx(employed), _rules(Decimal(1), False))
    assert (caught.value.code, caught.value.field) == (
        "invalid_input",
        "MedicalVisitEvent.event_date",
    )


@pytest.mark.parametrize("has_chain", [True, False])
def test_derived_visit_rate_uses_full_time_fixed_pay(*, has_chain: bool) -> None:
    """The visit rate uses (1500 base + 50 band + 10 CIA) / 156."""
    rules = cast(
        "SickPayRules",
        SimpleNamespace(
            ccnl=SimpleNamespace(medical_visit_hourly_divisor=Decimal(156))
        ),
    )
    chain = SimpleNamespace(
        base=Decimal(1500), seniority=Decimal(50), allowances_total=Decimal(10)
    )
    base = Mock(return_value=SimpleNamespace(rate=Decimal(18)))
    ctx = cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            sickness=SicknessTerms(rules=rules),
            hourly=SimpleNamespace(chain=chain if has_chain else None, base=base),
        ),
    )
    rate, notices = services._visit_rate(_VISIT, ctx)
    if has_chain:
        assert rate == Decimal(10)
        assert [(i.code, i.blocks) for i in notices] == [
            ("medical_visit_hourly_rate_reading", False)
        ]
        base.assert_not_called()
    else:
        assert (rate, notices) == (Decimal(18), ())
        base.assert_called_once()


def test_opt_in_is_only_the_converted_sickness_model() -> None:
    """An absent rule or a leave bank alone does not count towards sickness."""
    assert not services.counts_appointments(SicknessTerms())
    for roll, counts in (
        (None, False),
        (SimpleNamespace(medical_visit_hours_per_day=None), False),
        (SimpleNamespace(medical_visit_hours_per_day=Decimal(6)), True),
    ):
        rules = cast(
            "SickPayRules", SimpleNamespace(ccnl=SimpleNamespace(cumulation=roll))
        )
        assert services.counts_appointments(SicknessTerms(rules=rules)) is counts


def test_a_recorded_sickness_blocks_a_visit_on_its_day() -> None:
    """The visit cannot consume an already-recorded day of sickness."""
    ctx = _ctx((_NEXT, _NEXT))
    seen = Mock(wraps=SicknessHistory((_SICK,)))
    ctx = cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            sickness=SicknessTerms(employed=(_NEXT, _NEXT), history=seen),
            hourly=ctx.hourly,
        ),
    )
    visit = MedicalVisitEvent(_NEXT, hours=Decimal(3))
    with pytest.raises(InvalidInputError) as caught:
        services.hourly_visit_effect(visit, ctx, _rules(Decimal(1), False))
    assert caught.value.code == "invalid_input"
    seen.check.assert_called_once_with(
        SicknessEpisode("visit_2026-03-11", _NEXT, _NEXT), _NEXT
    )


def test_history_record_is_not_a_current_sickness_event() -> None:
    """The dated hours belong in opening history, not in the sickness handler."""
    recorded = SicknessEpisode("visit", _DAY, _DAY, medical_visit_hours=Decimal(3))
    with pytest.raises(InvalidInputError, match="MedicalVisitEvent"):
        _span(recorded, SicknessTerms(employed=(_DAY, _NEXT)))
