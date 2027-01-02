"""Distribuzione cooperativa: the week of a worker whose hours are not stated.

Text of 22 December 2011 (CNEL 92765) art. 113, p. 75, c. 1: "L'orario normale
di lavoro è fissato in 38 ore settimanali"; c. 5: 40 hours and divisor 168 for
"i lavoratori assunti successivamente alla data di sottoscrizione".  Renewal of
2024 (CNEL 183889) art. 147, p. 59: 40 hours and divisor 168 in the small firms.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")

_LAST, _NEXT = date(2011, 12, 22), date(2011, 12, 23)
_SMALL = {"subsector": "piccola_impresa_minore"}
_NOTICE = "full_time_week_default"


def _month(
    hired: date, week: int | None, employer: dict[str, str] | None = None
) -> PeriodResult:
    """Return March 2026 with ten hours of overtime.

    Returns:
        The result of the month.
    """
    return run(
        3,
        OvertimeEvent(date(2026, 3, 10), Decimal(10), kind=OvertimeKind.WEEKDAY),
        hired=hired,
        employment={
            "full_time_weekly_hours": None
            if week is None
            else WeeklyHours(Decimal(week))
        },
        employer=dict(employer or {}),
    )


def _permits(result: PeriodResult) -> Decimal:
    """Return the permit hours of a year the month accrues a twelfth of.

    Returns:
        The hours of the two buckets.
    """
    kept = {LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA}
    found = (b.accrued_twelfths for b in result.leave_balances if b.bucket in kept)
    return sum(found, Decimal(0))


@pytest.mark.parametrize(
    ("hired", "employer", "pay", "permits"),
    [
        (_LAST, {}, "128.29", 24),
        (_NEXT, {}, "126.00", 104),
        (_LAST, _SMALL, "126.00", 66),
        (_NEXT, _SMALL, "126.00", 66),
    ],
)
def test_the_week_follows_the_hire_and_the_firm(
    hired: date, employer: dict[str, str], pay: str, permits: int
) -> None:
    """1,764.02 / 165 x 1.20 x 10 = 128.29 at 38 hours, 24 hours of permits.

    At 40 hours 1,764.02 / 168 x 1.20 x 10 = 126.00 and 104 hours, all of them
    after four years; 66 in a small firm.
    """
    result = _month(hired, None, employer)

    assert amount(result, "_evt0") == Decimal(pay)
    assert _permits(result) == permits


@pytest.mark.parametrize(("hired", "week"), [(_LAST, 38), (_NEXT, 40)])
def test_the_default_pays_what_the_stated_week_pays(hired: date, week: int) -> None:
    """The same month, but for the notice, which does not block."""
    unstated, stated = _month(hired, None), _month(hired, week)
    notice = next(n for n in unstated.notices if n.code == _NOTICE)

    assert unstated.period_gross == stated.period_gross
    assert unstated.period_net == stated.period_net
    assert unstated.leave_balances == stated.leave_balances
    assert f"takes {week} hours" in notice.message
    assert _NOTICE not in {n.code for n in stated.notices}
    assert {str(b.detail) for b in unstated.blockers} == {
        str(b.detail) for b in stated.blockers
    }


def test_without_the_hire_day_the_notice_asks_for_it() -> None:
    """38 hours, the general week of c. 1."""
    result = run(employment={"full_time_weekly_hours": None, "employment_period": None})
    notice = next(n for n in result.notices if n.code == _NOTICE)

    assert "takes 38 hours" in notice.message
    assert "Employment.employment_period" in notice.message


def test_the_thirteenth_reads_no_hours() -> None:
    """An extra month has no notice of the week."""
    result = run(
        12,
        payroll=PayrollRun.thirteenth(2026, 12),
        employment={"full_time_weekly_hours": None},
    )

    assert _NOTICE not in {n.code for n in result.notices}


def test_a_part_time_still_states_its_full_time() -> None:
    """24 hours are a share of 38 or of 40: the fact stays missing."""
    result = run(
        employment={
            "full_time_weekly_hours": None,
            "weekly_hours": WeeklyHours(Decimal(24)),
        }
    )

    assert "full_time_weekly_hours" in {str(b.detail) for b in result.blockers}
    assert _NOTICE not in {n.code for n in result.notices}
