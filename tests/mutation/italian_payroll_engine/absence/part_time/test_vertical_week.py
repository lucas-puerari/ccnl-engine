"""Equivalent employer weeks on complete payroll runs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.absence.insured.extraordinary.inputs import (
    ExtraordinaryLeaveEvent,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import (
    AbsenceEvent,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

_JUNE = date(2026, 6, 1)
_MON_WED = ("8", "8", "8", "0", "0", "0", "0")
_TUE_THU_SAT = ("0", "8", "0", "8", "0", "8", "0")
_HORIZONTAL = ("4.8", "4.8", "4.8", "4.8", "4.8", "0", "0")
_COMPRESSED_FULL_TIME = ("14", "13", "13", "0", "0", "0", "0")
_MONTHLY = Decimal("1093.80")


def _pay(
    *events: WorkEvent,
    month: int = 6,
    week: tuple[str, ...] | None = _MON_WED,
    ccnl: str = "commercio-confcommercio",
    category: WorkerCategory | None = None,
) -> PeriodResult:
    """Calculate an isolated payslip.

    Returns:
        The result for the specified monthly pay period and schedule.
    """
    employment: dict[str, Any] = {}
    if week is not None:
        employment = {
            "weekly_hours": WeeklyHours(sum(map(Decimal, week), Decimal(0))),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            "work_pattern": WorkPattern(tuple(map(Decimal, week))),
        }
    if category is not None:
        employment["category"] = category
    return run(
        "regular",
        month,
        ccnl=ccnl,
        hired=date(2020, 1, 1),
        employment=employment,
        events=events,
    )


def _sick(last: int, *, first: int = 1) -> SicknessEpisode:
    """Build a June sickness episode.

    Returns:
        The episode with the reported inclusive dates.
    """
    return SicknessEpisode(
        str(first), _JUNE.replace(day=first), _JUNE.replace(day=last)
    )


@pytest.mark.parametrize("end", [3, 7])
def test_sickness_week_including_national_holiday(end: int) -> None:
    """June 2 is a holiday; it still has a unit in the six-day divisor."""
    result = _pay(_sick(end))
    assert result.unpaid_absence_deduction == Decimal("252.41")
    assert amount(result, "_evt0_crnz") == Decimal("252.41" if end == 3 else "126.21")
    decision = next(d for d in result.decisions if d.capability == "sickness")
    assert "ordinary_deduction_reading" in decision.inputs


def test_partial_week_and_unchanged_hourly_absence() -> None:
    """Two roster dates keep two units; 24 hours keep the hourly deduction."""
    assert _pay(_sick(2)).unpaid_absence_deduction == Decimal("84.14")
    event = AbsenceEvent(_JUNE, Decimal(24), end_date=_JUNE.replace(day=3))
    assert _pay(event).unpaid_absence_deduction == Decimal("260.43")


@pytest.mark.parametrize(("first", "end"), [(9, 13), (8, 14)])
def test_tuesday_thursday_saturday_week(first: int, end: int) -> None:
    """Inferring the preceding Monday must not depend on a Mon-Wed roster."""
    assert _pay(
        _sick(end, first=first), week=_TUE_THU_SAT
    ).unpaid_absence_deduction == Decimal("252.41")


@pytest.mark.parametrize("end", [2, 6])
def test_week_split_between_pay_periods(end: int) -> None:
    """One of the six units is in August; five are in September."""
    event = SicknessEpisode("split", date(2026, 8, 31), date(2026, 9, end))
    assert _pay(event, month=8).unpaid_absence_deduction == Decimal("42.07")
    assert _pay(event, month=9).unpaid_absence_deduction == Decimal("210.35")


@pytest.mark.parametrize("kind", ["sickness", "maternity", "parental"])
@pytest.mark.parametrize("roster_only", [True, False])
def test_whole_february(kind: str, *, roster_only: bool) -> None:
    """Twenty-four payable dates in February still cost the whole month."""
    spans = [(2, 4), (9, 11), (16, 18), (23, 25)] if roster_only else [(1, 28)]
    events: list[WorkEvent] = []
    for first, last in spans:
        a, b = date(2026, 2, first), date(2026, 2, last)
        if kind == "sickness":
            events.append(SicknessEpisode(str(first), a, b))
        elif kind == "maternity":
            events.append(MaternityLeaveEvent(a, b))
        else:
            events.append(
                ParentalLeaveEvent(a, b, date(2025, 1, 1), ParentalLeaveTaken(0, 0, 0))
            )
    assert _pay(*events, month=2).unpaid_absence_deduction == _MONTHLY


def test_holiday_need_not_be_reported_as_a_sick_day() -> None:
    """The two actual roster dates suffice when the intervening date is a holiday."""
    result = _pay(_sick(1), _sick(3, first=3))
    assert result.unpaid_absence_deduction == Decimal("252.41")
    decision = next(d for d in result.decisions if d.capability == "sickness")
    assert decision.inputs["ended_on"] == "2026-06-01"


def test_adjoining_sickness_episodes_share_one_week() -> None:
    """Adjacent spans cover the roster together without reclassifying the days."""
    result = _pay(_sick(2), _sick(3, first=3))
    assert result.unpaid_absence_deduction == Decimal("252.41")
    assert amount(result, "_evt0_abs") == Decimal("84.14")
    assert amount(result, "_evt1_abs") == Decimal("168.27")


@pytest.mark.parametrize(("end", "inps"), [(10, "56.00"), (14, "130.67")])
def test_maternity_net_top_up_reaches_lost_pay(end: int, inps: str) -> None:
    """The net target is identical; only the certified INPS days change."""
    event = MaternityLeaveEvent(
        _JUNE.replace(day=8),
        _JUNE.replace(day=end),
        maternity_base_pay=InpsSicknessBase(Decimal(600), Decimal(0)),
    )
    result = _pay(event, category=WorkerCategory.IMPIEGATO)
    assert result.unpaid_absence_deduction == Decimal("252.41")
    indemnity = amount(result, "_evt0_inps")
    supplement = amount(result, "_evt0_intg")
    assert indemnity == Decimal(inps)
    # Commercio employee contribution, as used in the CCNL net offset.
    factor = Decimal("0.9024333")
    assert (indemnity + supplement * factor).quantize(Decimal("0.01")) == (
        result.unpaid_absence_deduction * factor
    ).quantize(Decimal("0.01"))


@pytest.mark.parametrize("end", [3, 7])
def test_injury_keeps_accident_day_and_waiting_pay(end: int) -> None:
    """Monday remains paid; Thursday's off-roster waiting day is not deducted."""
    result = _pay(WorkInjuryEvent(_JUNE, _JUNE.replace(day=end)))
    assert result.unpaid_absence_deduction == Decimal("168.27")
    assert amount(result, "_evt0_crnz") == Decimal("50.48")
    decision = next(d for d in result.decisions if d.capability == "workplace_injury")
    assert decision.inputs["indemnity"] == Decimal("0.00" if end == 3 else "91.15")
    assert "ordinary_deduction_reading" in decision.inputs


@pytest.mark.parametrize("end", [3, 7])
def test_parental_keeps_its_inps_allocation(end: int) -> None:
    """Pauses are still excluded from the employer's INPS advance."""
    event = ParentalLeaveEvent(
        _JUNE, _JUNE.replace(day=end), date(2025, 1, 1), ParentalLeaveTaken(0, 0, 0)
    )
    result = _pay(event)
    assert result.unpaid_absence_deduction == Decimal("252.41")
    assert amount(result, "_evt0_inps") == Decimal("102.09")


@pytest.mark.parametrize(("end", "inps"), [(3, "294.48"), (7, "687.13")])
def test_extraordinary_leave_keeps_its_inps_days(end: int, inps: str) -> None:
    """The deduction is six units; the benefit still uses reported dates."""
    event = ExtraordinaryLeaveEvent(
        _JUNE, _JUNE.replace(day=end), last_fixed_pay=_MONTHLY, last_month_paid_days=13
    )
    result = _pay(event)
    assert result.unpaid_absence_deduction == Decimal("252.41")
    assert amount(result, "_evt0_inps") == Decimal(inps)


@pytest.mark.parametrize(
    ("week", "expected"),
    [(None, "210.35"), (_HORIZONTAL, "126.21"), (_COMPRESSED_FULL_TIME, "210.35")],
)
def test_full_time_and_horizontal_keep_their_cents(
    week: tuple[str, ...] | None, expected: str
) -> None:
    """The full-time and horizontal workers still deduct three of 26."""
    assert _pay(_sick(3), week=week).unpaid_absence_deduction == Decimal(expected)
