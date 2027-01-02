"""Funzioni Centrali: visits, therapies and examinations (c246097 art. 23)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import MedicalVisitEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    Permanent,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_DAY = date(2026, 9, 14)
_EXCEEDED = "medical_visit_hours_exceeded"


def _run(
    event: MedicalVisitEvent,
    *,
    weekly: str = "36",
    term_from: date | None = None,
    elements: tuple[IndividualElement, ...] = (),
    opening: PeriodState | None = None,
) -> PeriodResult:
    """Run September for a Funzionario of the Revenue Agency.

    Returns:
        The month with the visit.
    """
    return commercio_run(
        event,
        month=9,
        ccnl_id="funzioni-centrali-aran",
        level_code="FUNZIONARI",
        roles=frozenset({"administration_revenue_agency"}),
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        contract_type=FixedTerm(term_ends_on=date(2026, 12, 31))
        if term_from
        else Permanent(),
        employment_period=EmploymentPeriod(term_from or date(2020, 1, 1)),
        individual_elements=elements,
        opening=opening,
    )


def _lost(result: PeriodResult) -> Decimal:
    """Return what the visit takes off the pay.

    Returns:
        The days deducted less the sickness pay.
    """
    sign = {"absence_deduction": 1, "sickness_item": -1}
    return sum((i.amount * sign.get(i.kind, 0) for i in result.pay_items), Decimal(0))


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


def _visit(hours: str, used: str) -> MedicalVisitEvent:
    return MedicalVisitEvent(_DAY, hours=Decimal(hours), used_hours=Decimal(used))


def test_a_whole_day_loses_the_accessory_pay() -> None:
    """Art. 23(6), p. 33: 468.61 / 30 = 15.62, and 28.21 more of 846.15."""
    day = MedicalVisitEvent(_DAY, used_hours=Decimal(0), daily_hours=Decimal("7.2"))
    assert _lost(_run(day)) == Decimal("15.62")
    position = IndividualElement("retribuzione_di_posizione", Decimal("846.15"))
    # 468.61 + 846.15 = 1314.76, over 30 = 43.83.
    both = _run(day, elements=(position,))
    assert _lost(both) == Decimal("43.83")


def test_hours_keep_the_accessory_pay() -> None:
    """Art. 23(3)(b), p. 32: no cut of the first ten days on an hourly visit."""
    result = _run(_visit("3", "0"))
    assert _lost(result) == 0
    assert _EXCEEDED not in _codes(result)


@pytest.mark.parametrize(
    ("used", "week", "exceeded"),
    [
        pytest.param("16", "36", False, id="eighteen"),
        pytest.param("16.5", "36", True, id="over-eighteen"),
        pytest.param("7", "18", False, id="half-time-nine"),
        pytest.param("7.5", "18", True, id="half-time-over-nine"),
    ],
)
def test_eighteen_hours_a_year(used: str, week: str, *, exceeded: bool) -> None:
    """Art. 23(1) and (7), pp. 32-33: 18 hours, 18 x 18 / 36 = 9 at half time."""
    result = _run(_visit("2", used), weekly=week)
    assert (_EXCEEDED in _codes(result)) is exceeded


@pytest.mark.parametrize(
    ("hired", "used", "exceeded"),
    [
        pytest.param(date(2026, 7, 1), "7", False, id="nine"),
        pytest.param(date(2026, 7, 1), "7.5", True, id="over-nine"),
        pytest.param(date(2026, 7, 2), "0", True, id="under-six-months"),
    ],
)
def test_hours_of_a_fixed_term(hired: date, used: str, *, exceeded: bool) -> None:
    """Art. 30(1)(d)-(e), p. 45: July to December 18 x 184 / 365 = 9.07 hours.

    A contract one day short of six months has no visit leave.
    """
    result = _run(_visit("2", used), term_from=hired)
    assert (_EXCEEDED in _codes(result)) is exceeded
    assert _EXCEEDED not in _codes(_run(_visit("2", used)))


def _after_sickness(*earlier: SicknessEpisode) -> PeriodState:
    state = PeriodState.zero()
    return replace(state, accrual=replace(state.accrual, sickness_episodes=earlier))


@pytest.mark.parametrize(
    ("days", "lost"),
    [pytest.param(269, "0", id="day-270"), pytest.param(270, "5.19", id="day-271")],
)
def test_hours_follow_the_sickness_bands(days: int, lost: str) -> None:
    """Art. 23(2), p. 32: past 270 days 90%, 2696.60 / 156 x 3 x 10% = 5.19."""
    start = date(2025, 10, 1)
    earlier = SicknessEpisode("earlier", start, start + timedelta(days=days - 1))
    result = _run(_visit("3", "0"), opening=_after_sickness(earlier))
    assert _lost(result) == Decimal(lost)


def test_six_hours_of_visits_are_a_day_of_sickness() -> None:
    """Art. 23(4), p. 32: 269 days and two visits of three hours make 270."""
    start = date(2025, 10, 1)
    earlier = (
        SicknessEpisode("earlier", start, start + timedelta(days=268)),
        SicknessEpisode(
            "visit", date(2026, 9, 1), date(2026, 9, 1), medical_visit_hours=Decimal(3)
        ),
        SicknessEpisode(
            "second", date(2026, 9, 2), date(2026, 9, 2), medical_visit_hours=Decimal(3)
        ),
    )
    visit = _visit("3", "6")
    assert _lost(_run(visit, opening=_after_sickness(*earlier))) == Decimal("5.19")
    assert _lost(_run(visit, opening=_after_sickness(*earlier[:2]))) == 0
