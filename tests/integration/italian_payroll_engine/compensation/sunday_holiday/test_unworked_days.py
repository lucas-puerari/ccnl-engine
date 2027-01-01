"""Lavoro domestico art. 16 c. 2: the holidays on the days without hours.

A worker by the hour of level BS and 40 weekly hours: 1291.33 / 26 = 49.67 a
holiday, on top of the month, when the day has no hours in the week.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
    WorkPattern,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNL = "lavoro-domestico-non-convivente"
_WEEKDAYS = (8, 8, 8, 8, 8, 0, 0)
_SIX_DAYS = (7, 7, 7, 7, 7, 5, 0)


def _run(
    month: int,
    days: tuple[int, ...] | None,
    *,
    level: str = "BS",
    patron: str | None = None,
    hired: date = date(2025, 1, 1),
    months: frozenset[int] | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    hours = None if days is None else tuple(Decimal(d) for d in days)
    pattern = None if hours is None and months is None else WorkPattern(hours, months)
    week = Decimal(30 if level == "PRESENZA_NOTTE" else 40)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                weekly_hours=WeeklyHours(week),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                work_pattern=pattern,
            ),
            employer=EmployerProfile(headcount=Headcount(1), patron_saint_day=patron),
            facts=PeriodFacts(contributable_hours=ContributableHours(Decimal(100))),
        )
    )


def _quota(result: PeriodResult) -> tuple[str | None, Decimal]:
    """Return the days of the holiday decision and their pay.

    Returns:
        ``(None, 0)`` when the run decides nothing on the holidays.
    """
    found = [d for d in result.decisions if d.capability == "sunday_holiday"]
    if not found:
        return None, Decimal(0)
    (decision,) = found
    return str(decision.inputs["days"]), decision.amount or Decimal(0)


def _notice(result: PeriodResult) -> list[str]:
    return [i.message for i in result.issues if i.code == "holiday_weekdays_unknown"]


@pytest.mark.parametrize(
    ("month", "days", "listed", "paid"),
    [
        (4, _WEEKDAYS, "2026-04-25", "49.67"),
        (4, _SIX_DAYS, None, "0"),
        (4, (0, 10, 10, 10, 10, 0, 0), "2026-04-06,2026-04-25", "99.33"),
        (6, _WEEKDAYS, None, "0"),
        (11, (0, 10, 10, 10, 10, 0, 0), "2026-11-01", "49.67"),
        (10, _WEEKDAYS, "2026-10-04", "49.67"),
    ],
)
def test_a_holiday_without_hours_adds_a_day(
    month: int, days: tuple[int, ...], listed: str | None, paid: str
) -> None:
    """Sundays are paid by c. 4, once, whatever the hours of the week.

    25 April 2026 is a Saturday, Easter Monday 6 April; 1 November and 4
    October are Sundays.
    """
    result = _run(month, days)

    assert _quota(result) == (listed, Decimal(paid))
    assert _notice(result) == []


def test_the_patron_saint_day_counts_too() -> None:
    """Art. 16 c. 1 lists the patron: 7 December 2026 is a Monday."""
    monday_off = (0, 10, 10, 10, 10, 0, 0)

    december = _quota(_run(12, monday_off, patron="12-07"))
    assert december == ("2026-12-26,2026-12-07", Decimal("99.33"))
    assert _quota(_run(12, _WEEKDAYS, patron="12-07"))[0] == "2026-12-26"
    assert _quota(_run(7, _WEEKDAYS, patron="07-04"))[0] == "2026-07-04"


def test_a_level_paid_by_the_month_holds_every_holiday() -> None:
    """The night presence has a monthly value: c. 2 is of the hourly work."""
    result = _run(4, (6, 6, 6, 6, 6, 0, 0), level="PRESENZA_NOTTE")

    assert _quota(result) == (None, Decimal(0))
    assert _notice(_run(4, None, level="PRESENZA_NOTTE")) == []


@pytest.mark.parametrize("months", [None, frozenset(range(1, 13))])
def test_the_hours_of_each_day_are_asked(months: frozenset[int] | None) -> None:
    """A pattern of months alone does not tell the days either."""
    (message,) = _notice(_run(4, None, months=months))

    assert "2026-04-06, 2026-04-25 is taken as a day worked" in message
    assert _quota(_run(4, None, months=months)) == (None, Decimal(0))


@pytest.mark.parametrize(
    ("month", "hired"),
    [
        (3, date(2025, 1, 1)),
        (11, date(2025, 1, 1)),
        (6, date(2026, 6, 3)),
    ],
    ids=["no-holiday", "on-a-sunday", "before-the-hire"],
)
def test_nothing_is_asked_without_a_holiday_to_pay(month: int, hired: date) -> None:
    """March has none, 1 November is a Sunday, 2 June precedes the hire."""
    assert _notice(_run(month, None, hired=hired)) == []


def test_the_tredicesima_asks_nothing() -> None:
    """The holidays are paid with the month, not with the extra month."""
    result = _run(12, None, run=PayrollRun.thirteenth(2026, 12))

    assert _notice(result) == []
    assert len(_notice(_run(12, None))) == 1
