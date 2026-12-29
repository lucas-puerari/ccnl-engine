"""The hours away, at what an hour of work adds to the TFR base."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.absence.rules import AbsenceTerms
from italian_payroll_engine.compensation.hourly.absence.suspension.rules import (
    suspended_pay,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

_MONDAY = date(2026, 3, 2)


def _terms() -> AbsenceTerms:
    spec = load_ccnl("edilizia-artigianato-cna").parameters.hourly_pay
    assert spec is not None
    return AbsenceTerms(
        percentages=tuple(
            (p, p.absence) for p in spec.percentages if p.absence is not None
        ),
        chain=MonthlyPayChain(base=Decimal(1730), seniority=Decimal(0), allowances=()),
        divisor=Decimal(173),
        weekly_hours=None,
        week_days=None,
        holidays=load_national_holidays(),
        rule="rule",
        rule_version="1",
        day=_MONDAY,
        tfr_hour=Decimal("12.345"),
    )


def _days(first: date, count: int) -> Iterable[date]:
    return (first + timedelta(n) for n in range(count))


@pytest.mark.parametrize(
    ("first", "count", "pay"),
    [
        (_MONDAY, 1, "98.76"),
        (_MONDAY, 7, "493.80"),
        (date(2026, 3, 7), 2, "0"),
        # Easter Monday, 6 April, is paid with the holidays of the month.
        (date(2026, 4, 6), 5, "395.04"),
    ],
    ids=["day", "week", "weekend", "holiday"],
)
def test_the_working_days_have_the_hours_of_the_week(
    first: date, count: int, pay: str
) -> None:
    """Eight hours at 12.345 for each day from Monday to Friday."""
    assert suspended_pay(_terms(), _days(first, count)) == Decimal(pay)


def test_the_hours_of_a_part_time() -> None:
    """Twenty hours over four days: five a day."""
    terms = replace(_terms(), weekly_hours=Decimal(20), week_days=4)
    assert suspended_pay(terms, _days(_MONDAY, 5)) == Decimal("246.90")


def test_hours_away_on_other_days() -> None:
    """One day and three hours, rounded together: 11 x 12.345."""
    away = suspended_pay(_terms(), (_MONDAY,), Decimal(3))
    assert away == Decimal("135.80")
    assert suspended_pay(_terms(), (), Decimal(3)) == Decimal("37.04")


def test_a_monthly_pay_keeps_it_by_itself() -> None:
    """No terms, nothing to add."""
    assert suspended_pay(None, (_MONDAY,), Decimal(3)) == 0
