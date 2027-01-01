"""The patron saint day that becomes permits (Logistica art. 60, mobile staff)."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.patron.rules import (
    PatronDay,
    patron_permit_day,
)

_OPTIONS = load_ccnl(
    "logistica-trasporto-confetra-viaggiante"
).parameters.employer_options
_EMPLOYED = EmploymentPeriod(date(2026, 3, 10), date(2026, 3, 20))


def _day(
    patron: str | None,
    month: date = date(2026, 3, 1),
    *,
    choice: str = "permits",
    period: EmploymentPeriod | None = None,
    suspended: frozenset[date] = frozenset(),
) -> PatronDay | None:
    employer = EmployerProfile(
        headcount=Headcount(20),
        patron_saint_day=patron,
        options={"patron_permits": choice},
    )
    return patron_permit_day(_OPTIONS, employer, month, period, suspended)


def test_an_employer_that_keeps_the_holiday_has_no_patron_permits() -> None:
    """Nothing to accrue on."""
    assert _day("03-19", choice="holiday") is None


def test_an_unstated_patron_day_is_marked() -> None:
    """The permits replace a day the employer did not name."""
    assert _day(None) == PatronDay(None, stated=False)


@pytest.mark.parametrize(
    ("patron", "period", "suspended", "day"),
    [
        ("03-19", None, frozenset(), date(2026, 3, 19)),
        # The first and the last day of the employment count.
        ("03-10", _EMPLOYED, frozenset(), date(2026, 3, 10)),
        ("03-20", _EMPLOYED, frozenset(), date(2026, 3, 20)),
        ("03-09", _EMPLOYED, frozenset(), None),
        ("03-21", _EMPLOYED, frozenset(), None),
        ("04-19", None, frozenset(), None),
        ("03-19", None, frozenset({date(2026, 3, 19)}), None),
    ],
)
def test_the_day_counts_in_its_month_within_the_employment(
    patron: str,
    period: EmploymentPeriod | None,
    suspended: frozenset[date],
    day: date | None,
) -> None:
    """Outside an absence that suspends the accrual."""
    assert _day(patron, period=period, suspended=suspended) == PatronDay(day)


@pytest.mark.parametrize(("year", "day"), [(2026, 28), (2028, 29)])
def test_a_patron_of_29_february_falls_on_the_last_day_of_february(
    year: int, day: int
) -> None:
    """The closest day of the month in a common year."""
    assert _day("02-29", date(year, 2, 1)) == PatronDay(date(year, 2, day))
