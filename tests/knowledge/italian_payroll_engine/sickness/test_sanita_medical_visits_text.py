"""Sanità Art. 54 (2019-2021, PDF pp. 78-79) and Art. 40 sickness bands."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import MedicalVisitEvent, SicknessEpisode
from italian_payroll_engine.inputs import FixedTerm, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.sanita_cases import run as sanita_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")

_MARCH = date(2026, 3, 10)
_FEBRUARY = date(2026, 2, 10)


def _record(days: int) -> PeriodState:
    start = date(2025, 1, 1)
    earlier = SicknessEpisode("earlier", start, start + timedelta(days=days - 1))
    state = PeriodState.zero()
    return replace(state, accrual=replace(state.accrual, sickness_episodes=(earlier,)))


def _run(
    *events: MedicalVisitEvent | SicknessEpisode,
    month: int = 3,
    opening: PeriodState | None = None,
    weekly_hours: WeeklyHours | None = None,
    full_time_weekly_hours: WeeklyHours | None = None,
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"rischio_radiologico"}),
        month=month,
        opening=opening,
        weekly_hours=weekly_hours,
        full_time_weekly_hours=full_time_weekly_hours,
    )


def _deduction(result: PeriodResult) -> Decimal:
    return sum(
        (item.amount for item in result.pay_items if item.kind == "absence_deduction"),
        Decimal(0),
    )


def test_hourly_visits_use_sickness_rates_and_preserve_accessories() -> None:
    """3 hours at 90%: (2,076.58 + 76.92 + 20.77 + 103.29)/156 x 3 x 10%."""
    event = MedicalVisitEvent(_MARCH, hours=Decimal(3), used_hours=Decimal(0))
    assert _deduction(_run(event, opening=_record(269))) == 0
    assert _deduction(_run(event, opening=_record(270))) == Decimal("4.38")
    assert _deduction(_run(event, opening=_record(360))) == Decimal("21.90")


def test_six_visit_hours_cross_the_sickness_band() -> None:
    """3 hours in February + 3 in March advance 269 to 270, not 271.

    The visits retain full pay. The next sick day at 90% excludes the
    accessory pay: (2,076.58 + 76.92 + 20.77)/26 x 90% = EUR 75.26.
    """
    february = MedicalVisitEvent(_FEBRUARY, hours=Decimal(3), used_hours=Decimal(0))
    feb = _run(february, month=2, opening=_record(269))
    assert _deduction(feb) == 0
    assert feb.closing_state.accrual.sickness_episodes[-1].medical_visit_hours == 3
    march = MedicalVisitEvent(_MARCH, hours=Decimal(3), used_hours=Decimal(3))
    next_day = _MARCH + timedelta(days=1)
    sick = SicknessEpisode("next", next_day, next_day)
    result = _run(sick, march, opening=feb.closing_state)
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "sickness_item" and "_evt0_" in item.item_id
    ] == [Decimal("75.26")]


def test_daily_visit_reduces_first_day_accessories() -> None:
    """Daily leave withholds EUR 103.29/26 accessory pay (EUR 3.97)."""
    event = MedicalVisitEvent(_MARCH, used_hours=Decimal(0), daily_hours=Decimal("7.2"))
    result = _run(event)
    paid = sum(
        (item.amount for item in result.pay_items if item.kind == "sickness_item"),
        Decimal(0),
    )
    assert _deduction(result) - paid == Decimal("3.97")
    assert (
        result.closing_state.accrual.sickness_episodes[-1].medical_visit_hours is None
    )


def test_part_time_visit_limit() -> None:
    """18 hours x 18/36 leaves nine hours, not the full-time reserve."""
    event = MedicalVisitEvent(_MARCH, hours=Decimal(2), used_hours=Decimal(8))
    result = _run(
        event,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert "medical_visit_hours_exceeded" in {issue.code for issue in result.issues}
    assert _deduction(result) == 0
    assert not result.closing_state.accrual.sickness_episodes


def test_fixed_term_visit_bank_rounds_up_and_carries_to_permanent() -> None:
    """Art. 51 c. 1 e, f, h, PDF pp. 74-75: 18 x 213/365 = 10.504, up to 11.

    Three March hours after eight are paid whole: EUR 2,298.21. On a later
    permanent hire, 11 prior hours leave seven of 18, not a fresh 18 hours.
    """
    leave = MedicalVisitEvent(_MARCH, hours=Decimal(3), used_hours=Decimal(8))
    term = FixedTerm(term_ends_on=date(2026, 8, 1))
    fixed = sanita_run(3, leave, hired=date(2026, 1, 1), fixed_term=term)
    (decision,) = (
        d for d in fixed.decisions if d.reason_code == "medical_visit_hourly"
    )
    assert decision.inputs["hours_limit"] == 11
    assert gross_before_public_tfr(fixed) == Decimal("2298.21")

    after = MedicalVisitEvent(
        date(2026, 9, 10), hours=Decimal("7.1"), used_hours=Decimal(11)
    )
    permanent = sanita_run(9, after, hired=date(2026, 9, 1))
    assert "medical_visit_hours_exceeded" in {issue.code for issue in permanent.issues}


def test_short_fixed_term_has_no_contractual_visit_bank() -> None:
    """Art. 51 c. 1 e, PDF pp. 74-75: a five-month term gives no visit bank.

    March ordinary pay remains EUR 2,298.21, but the visit is blocked: missing
    prior usage cannot turn zero entitlement into fully paid contractual leave.
    """
    term = FixedTerm(term_ends_on=date(2026, 5, 31))
    result = sanita_run(
        3,
        MedicalVisitEvent(_MARCH, hours=Decimal(3)),
        hired=date(2026, 1, 1),
        fixed_term=term,
    )
    assert gross_before_public_tfr(result) == Decimal("2298.21")
    assert "medical_visit_hours_exceeded" in {issue.code for issue in result.issues}
    assert not result.closing_state.accrual.sickness_episodes
