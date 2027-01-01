"""Permits that accrue on the days of the festivities L. 54/1977 abolished."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.abolished.rules import (
    AbolishedDay,
    abolished_festivities,
    festivities_served,
    festivity_twelfths,
)
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.rules import accrue_month
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.types import LeaveBucket

_NONE: frozenset[date] = frozenset()
_RULES = LeaveRules(
    default_annual_days=Decimal(20),
    permits=(
        PermitRules(
            bucket=LeaveBucket.EX_FESTIVITA,
            annual_hours=(PermitHours(hours=Decimal(32)),),
            abolished_festivities=True,
        ),
    ),
)


@pytest.mark.parametrize(
    ("year", "ascension", "corpus_domini"),
    [
        (2026, date(2026, 5, 14), date(2026, 6, 4)),
        (2027, date(2027, 5, 6), date(2027, 5, 27)),
    ],
)
def test_the_days_of_a_year(year: int, ascension: date, corpus_domini: date) -> None:
    """Easter is on 5 April 2026 and on 28 March 2027; both feasts on a Thursday."""
    assert abolished_festivities(year) == (
        date(year, 3, 19),
        ascension,
        corpus_domini,
        date(year, 6, 29),
    )


@pytest.mark.parametrize(
    ("month", "served"), [(1, 0), (3, 1), (4, 0), (5, 1), (6, 2), (7, 0)]
)
def test_the_days_of_each_month(month: int, served: int) -> None:
    """San Giuseppe in March, the Ascension in May, two days in June 2026."""
    assert festivities_served(date(2026, month, 1), None, _NONE) == served


@pytest.mark.parametrize(
    ("started", "ended", "served"),
    [
        (date(2026, 3, 19), None, 1),
        (date(2026, 3, 20), None, 0),
        (date(2026, 1, 1), date(2026, 3, 19), 1),
        (date(2026, 1, 1), date(2026, 3, 18), 0),
    ],
    ids=["hired-on-it", "hired-after", "ended-on-it", "ended-before"],
)
def test_the_day_must_be_of_the_employment(
    started: date, ended: date | None, served: int
) -> None:
    """19 March counts from the day of the hire to the last day."""
    period = EmploymentPeriod(started, ended)
    assert festivities_served(date(2026, 3, 1), period, _NONE) == served


def test_a_day_without_pay_accrues_nothing() -> None:
    """Corpus Domini on unpaid leave: Santi Pietro e Paolo alone in June."""
    absent = frozenset({date(2026, 6, 4)})
    assert festivities_served(date(2026, 6, 1), None, absent) == 1


def test_a_local_patron_holiday_is_not_an_abolished_day() -> None:
    """An agreement can name November and exclude a coincident patron date."""
    days = (AbolishedDay.SAINTS_PETER_AND_PAUL, AbolishedDay.NATIONAL_UNITY)
    week = (Decimal(1),) * 5 + (Decimal(0),) * 2
    assert (
        festivities_served(
            date(2026, 6, 1), None, _NONE, week, days=days, patron="06-29"
        )
        == 0
    )
    assert (
        festivities_served(
            date(2026, 11, 1), None, _NONE, week, days=days, patron="06-29"
        )
        == 1
    )
    assert festivity_twelfths(1, 5) == Decimal("2.4")


@pytest.mark.parametrize(("served", "twelfths"), [(0, 0), (1, 3), (2, 6)])
def test_each_day_is_a_quarter_of_the_year(served: int, twelfths: int) -> None:
    """Three twelfths a day."""
    assert festivity_twelfths(served) == Decimal(twelfths)


@pytest.mark.parametrize(
    ("festivities", "known", "ratio", "hours"),
    [
        (0, True, None, "0"),
        (1, True, None, "8"),
        (2, True, None, "16"),
        (1, False, None, "8"),
        (1, True, "0.5", "4"),
    ],
)
def test_a_month_accrues_its_days(
    festivities: int, known: bool, ratio: str | None, hours: str
) -> None:
    """Eight hours a day, four at half time; a fraction of month does not matter."""
    facts = AccrualFacts(
        year=2026,
        month=6,
        service=MonthService(served=5, days=30, known=known),
        headcount=20,
        part_time_ratio=None if ratio is None else Decimal(ratio),
        festivities=festivities,
    )
    (balance,) = accrue_month(LeaveAccount(), _RULES, facts).balances

    assert (balance.accrued, balance.exact) == (Decimal(hours), known)
