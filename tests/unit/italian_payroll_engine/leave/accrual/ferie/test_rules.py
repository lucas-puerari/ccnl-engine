"""The leave year of a CCNL (FISM art. 64: 1 September to 31 August)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.accrual.ferie.rules import leave_year
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.rules import accrue_month
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.types import MonthCredit


def _rules(**stated: object) -> LeaveRules:
    return LeaveRules(default_annual_days=Decimal(30), **stated)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("first_month", "day", "year"),
    [
        (1, date(2026, 1, 1), 2026),
        (1, date(2026, 12, 31), 2026),
        (9, date(2026, 8, 31), 2026),
        (9, date(2026, 9, 1), 2027),
        (12, date(2026, 11, 30), 2026),
        (12, date(2026, 12, 1), 2027),
        (2, date(2026, 1, 31), 2026),
        (2, date(2026, 2, 1), 2027),
    ],
)
def test_a_leave_year_is_named_by_the_year_it_ends_in(
    first_month: int, day: date, year: int
) -> None:
    """The month that opens it, and the day before."""
    accrual = FerieAccrual(first_month=first_month)

    assert accrual.year_of(day) == year
    assert leave_year(_rules(ferie_accrual=accrual), day) == year


def test_without_a_leave_year_it_is_the_calendar_one() -> None:
    """No rules, or no accrual."""
    assert leave_year(None, date(2026, 12, 31)) == 2026
    assert leave_year(_rules(), date(2026, 12, 31)) == 2026
    assert FerieAccrual().first_month == 1


@pytest.mark.parametrize("month", [0, 13])
def test_a_month_is_one_of_twelve(month: int) -> None:
    """Neither 0 nor 13."""
    with pytest.raises(ValidationError):
        FerieAccrual(first_month=month)


@pytest.mark.parametrize(("month", "year"), [(8, 2026), (9, 2027)])
def test_the_accrual_goes_to_the_leave_year(month: int, year: int) -> None:
    """August closes 2026, September opens 2027."""
    rules = _rules(
        ferie_accrual=FerieAccrual(
            month_credit=MonthCredit.MORE_THAN_HALF, first_month=9
        )
    )
    facts = AccrualFacts(
        year=2026,
        month=month,
        service=MonthService(served=30, days=30),
        headcount=10,
        hired_on=date(2020, 1, 1),
        seniority_months=60,
    )
    (balance,) = accrue_month(LeaveAccount(), rules, facts).balances

    assert (balance.year, balance.accrued_twelfths) == (year, Decimal(30))


@pytest.mark.parametrize(("first_month", "refused"), [(1, False), (9, True)])
def test_the_hours_of_the_period_read_the_calendar_year(
    first_month: int, refused: bool
) -> None:
    """The clause of Studi on the hours of the accrual needs January."""
    work = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert work is not None
    assert work.leave_rules is not None
    assert work.leave_rules.period_hours is not None
    stated: dict[str, object] = {
        "period_hours": work.leave_rules.period_hours,
        "ferie_accrual": FerieAccrual(first_month=first_month),
    }
    if refused:
        with pytest.raises(ValidationError, match="reads the calendar year"):
            _rules(**stated)
    else:
        assert _rules(**stated).period_hours is not None
