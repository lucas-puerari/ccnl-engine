"""Studi professionali arts. 49, 91, 98 and 99: the ferie and the permits.

Testo ufficiale of April 2026, PDF pages.

- Art. 99 (p. 95): 26 days of ferie "su 6 (sei) giorni", 22 on the short week;
  art. 49 (p. 75): the same days for a part time, paid in proportion.
- Art. 91 c. 2 (p. 90): 40 hours of permits on five days, 66 on six;
  art. 48 (p. 75): in proportion to the hours for a part time.
- Art. 91 c. 3 (p. 90): for the workers hired in the life of the contract 50%
  "a partire dal dodicesimo mese successivo all'assunzione", 75% from the
  twenty-fourth to the thirty-sixth, 100% after.
- Art. 98 (p. 95): 32 hours in place of the four abolished holidays, paid at
  the daily pay when not taken; art. 101 c. 2 (p. 95): the ferie by twelfths.
- Art. 91 c. 5 (p. 90): the permits not taken are paid at the retribuzione di
  fatto of the deadline.

Level 3, 1,750.37 a month: a day 67.3219, an hour 10.2963.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def _run(**worker: Any) -> Any:  # noqa: ANN401
    return commercio_run(
        ccnl_id="studi-professionali-confprofessioni", level_code="3", **worker
    )


def _year(result: Any) -> list[int]:  # noqa: ANN401
    """Return twelve times the ferie, the ROL and the ex festività of the month.

    Returns:
        The days and the hours of a year.
    """
    return [round(b.accrued * 12) for b in result.leave_balances]


@pytest.mark.parametrize(
    ("worker", "year"),
    [
        ({}, [22, 40, 32]),
        ({"full_time_week_days": 6}, [26, 66, 32]),
        (_HALF, [22, 20, 16]),
    ],
    ids=["five-days", "six-days", "half-time"],
)
def test_the_leave_of_a_year(worker: dict[str, Any], year: list[int]) -> None:
    """A twelfth of each in the month."""
    assert _year(_run(**worker)) == year


@pytest.mark.parametrize(
    ("hired", "hours"),
    [
        (date(2025, 5, 1), 0),
        (date(2025, 4, 1), 20),
        (date(2024, 4, 1), 30),
        (date(2024, 2, 1), 40),
    ],
    ids=["eleventh-month", "twelfth", "twenty-fourth", "hired-before-the-contract"],
)
def test_the_ramp_of_the_new_hired(hired: date, hours: int) -> None:
    """March 2026: the ROL grows by steps, the ex festività are whole."""
    result = _run(employment_period=EmploymentPeriod(hired))

    assert _year(result) == [22, hours, 32]


@pytest.mark.parametrize(
    ("worker", "paid"),
    [({}, ["123.42", "34.32", "22.44"]), (_HALF, ["61.71", "17.16", "11.22"])],
    ids=["full", "half"],
)
def test_the_leave_left_at_the_end(worker: dict[str, Any], paid: list[str]) -> None:
    """The twelfth of March: 22 days, 40 hours, 32 hours as four days."""
    period = EmploymentPeriod(
        date(2020, 1, 1),
        date(2026, 3, 31),
        TerminationCause.RESIGNATION,
    )
    result = _run(employment_period=period, **worker)
    found = [
        amounts(result, f"leave_{bucket}")[0]
        for bucket in ("ferie", "rol", "ex_festivita")
    ]

    assert found == [Decimal(p) for p in paid]
