"""Lapidei industria: CCNL of 17 April 2008 and renewal of 3 May 2013.

Minima of 2026: E 1,375.70, D 1,492.31, C 1,582.64 from July 2025 and
1,662.64 from July 2026, AS 2,327.13; contingenza of C 518.37, EDR 10.33.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("lapidei-industria")

_CCNL = "lapidei-industria"


def _run(
    level: str,
    month: int = 3,
    *,
    hired: date = date(2025, 1, 1),
    months_of_apprenticeship: int | None = None,
    events: tuple[WorkEvent, ...] = (),
) -> PeriodResult:
    return regular_period(
        month=month,
        employment=Employment(
            ccnl_id=_CCNL,
            level_code=level,
            contract_type=Permanent()
            if months_of_apprenticeship is None
            else Apprentice(months_elapsed=months_of_apprenticeship),
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
        ),
        events=events,
    )


def _paid(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]


@pytest.mark.parametrize(
    ("destination", "months", "base"),
    [
        ("D", 0, "1375.70"),
        ("D", 17, "1375.70"),
        ("C", 0, "1375.70"),
        ("C", 17, "1375.70"),
        ("C", 18, "1492.31"),
        ("C", 29, "1492.31"),
        ("C", 30, "1582.64"),
    ],
)
def test_the_minimum_of_the_apprentice_by_month(
    destination: str, months: int, base: str
) -> None:
    """Renewal of 2013, PDF pp. 34-35: the level the month is paid at.

    To D, one level below (E) for the 18 months.  To C: two below (E) in the
    first half of 36 months, one below (D) in the second, C in the last six.
    """
    result = _run(destination, months_of_apprenticeship=months)

    assert _paid(result, "base_salary") == [Decimal(base)]


@pytest.mark.parametrize("level", ["C", "AS"])
def test_the_edr(level: str) -> None:
    """Art. 9 (2008 text, PDF p. 21): 10.33 a month, whatever the level."""
    assert _paid(_run(level), "allowance_EDR") == [Decimal("10.33")]


@pytest.mark.parametrize(
    ("level", "hired", "steps"),
    [
        ("C", date(2025, 1, 1), []),
        ("C", date(2022, 1, 1), ["17.64"]),
        ("C", date(2010, 1, 1), ["44.10"]),
        ("AS", date(2010, 1, 1), ["65.05"]),
    ],
    ids=["one-year", "two-steps", "five-at-most", "five-of-AS"],
)
def test_the_biennial_increments(level: str, hired: date, steps: list[str]) -> None:
    """Art. 22 (p. 28): five biennial steps, 8.82 at C and 13.01 at AS."""
    assert _paid(_run(level, hired=hired), "seniority") == [Decimal(a) for a in steps]


def test_eight_hours_of_unpaid_absence() -> None:
    """Art. 10 (p. 21): the hour is the month over 174.

    (1,582.64 + 518.37 + 10.33) / 174 x 8 = 97.07.
    """
    result = _run("C", events=(AbsenceEvent(date(2026, 3, 10), Decimal(8)),))

    assert result.unpaid_absence_deduction == Decimal("97.07")


def test_ognissanti_on_a_sunday() -> None:
    """Art. 18 (p. 26): one more quota of 1/25 of the global pay.

    November 2026, level C: (1,662.64 + 518.37 + 10.33) / 25 = 87.65.
    """
    assert _paid(_run("C", 11), "sunday_holiday") == [Decimal("87.65")]


def test_one_hour_uses_the_article_10_monthly_divisor() -> None:
    """Art. 10 p. 21: (1,582.64 + 518.37 + 10.33) / 174 = 12.13."""
    result = _run("C", events=(AbsenceEvent(date(2026, 3, 10), Decimal(1)),))
    assert result.unpaid_absence_deduction == Decimal("12.13")
