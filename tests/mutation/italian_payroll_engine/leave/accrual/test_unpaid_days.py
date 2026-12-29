"""The measures of an absence without pay on a permit bucket."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.leave.accrual.credit.rules import (
    month_credit,
    paid_month_credit,
)
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.rules import accrue_month
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit
from tests.knowledge.italian_payroll_engine.leave.unpaid_absence_cases import (
    accrued,
    month,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

#: April 2026 with a suspended day, and the same month with six days unpaid.
_FACTS = AccrualFacts(
    year=2026,
    month=4,
    service=MonthService(served=29, days=30, working=25),
    headcount=10,
    unpaid_share=Decimal("0.25"),
    parental_share=Decimal("0.75"),
    employment=MonthService(served=30, days=30, working=26),
    paid=MonthService(served=24, days=30, working=13),
    paid_no_parental=MonthService(served=11, days=30, working=6),
    worked=MonthService(served=8, days=30, working=3),
)


def _permit(
    *,
    by_day: bool = False,
    parental: bool = False,
    unserved: bool = False,
    worked: bool = False,
) -> PermitRules:
    return PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(120)),),
        month_credit=MonthCredit.TWENTY_SIXTHS,
        absences_by_day=by_day,
        parental_leave_unserved=parental,
        unpaid_days_unserved=unserved,
        worked_days_only=worked,
    )


def _hours(facts: AccrualFacts, permit: PermitRules) -> Decimal:
    leave = LeaveRules(default_annual_days=Decimal(20), permits=(permit,))
    account = accrue_month(LeaveAccount(), leave, facts)
    (found,) = [b.accrued for b in account.balances if b.bucket is LeaveBucket.ROL]
    return Decimal(found).quantize(Decimal("0.0001"))


@pytest.mark.parametrize(
    ("permit", "hours"),
    [
        (_permit(), "9.6154"),
        (_permit(unserved=True), "5.0000"),
        (_permit(unserved=True, parental=True), "2.3077"),
        (_permit(by_day=True), "7.5000"),
        (_permit(by_day=True, parental=True), "2.5000"),
        (_permit(worked=True), "1.1538"),
    ],
    ids=[
        "month-rule",
        "unserved",
        "unserved-parental",
        "by-day",
        "by-day-parental",
        "worked",
    ],
)
def test_each_measure_reads_its_own_days(permit: PermitRules, hours: str) -> None:
    """10 hours x 25/26, x 13/26, x 6/26, x 3/4, x 1/4 and x 3/26."""
    assert _hours(_FACTS, permit) == Decimal(hours)


@pytest.mark.parametrize(
    "facts",
    [replace(_FACTS, paid=None), replace(_FACTS, employment=None)],
    ids=["no-paid", "no-employment"],
)
def test_the_unserved_days_fall_back_on_the_service(facts: AccrualFacts) -> None:
    """Facts that count no paid days keep the days served."""
    assert _hours(facts, _permit(unserved=True)) == Decimal("9.6154")


@pytest.mark.parametrize("name", ["worked", "employment"])
def test_the_worked_days_fall_back_on_the_service(name: str) -> None:
    """Facts that count no days of work keep the days served."""
    facts = (
        replace(_FACTS, worked=None)
        if name == "worked"
        else replace(_FACTS, employment=None)
    )
    assert _hours(facts, _permit(worked=True)) == Decimal("9.6154")


def _april(served: int, working: int, *, known: bool = True) -> MonthService:
    return MonthService(served=served, days=30, working=working, known=known)


@pytest.mark.parametrize(
    ("employment", "paid", "credit"),
    [
        (_april(30, 24), _april(29, 23), "25"),
        (_april(30, 27), _april(29, 26), "25"),
        (_april(15, 13), _april(14, 12), "12"),
        (_april(30, 27), _april(1, 1), "0"),
        (_april(30, 24), _april(0, 0), "0"),
        (_april(30, 24), _april(1, 0), "2"),
    ],
    ids=["of-24", "of-27", "hired-in", "below-zero", "no-paid-day", "a-sunday-paid"],
)
def test_a_day_absent_takes_a_twenty_sixth(
    employment: MonthService, paid: MonthService, credit: str
) -> None:
    """The month less the days absent, in twenty-sixths."""
    rule = MonthCredit.TWENTY_SIXTHS
    found = paid_month_credit(rule, employment, paid, 7)

    assert (found[0] * 26).quantize(Decimal(1)) == Decimal(credit)
    assert found[1:] == (True, 7)


@pytest.mark.parametrize(
    ("rule", "credit"),
    [(MonthCredit.HALF_OR_MORE, 0), (MonthCredit.CUMULATED, 1), (None, 0)],
)
def test_the_other_rules_count_the_paid_days(
    rule: MonthCredit | None, credit: int
) -> None:
    """14 days are no month, but with 7 before them they make 15 and more."""
    paid = _april(14, 12)
    found = paid_month_credit(rule, _april(30, 26), paid, 7)

    assert found == month_credit(rule, paid, 7)
    assert found[0] == credit


def test_an_unknown_absence_leaves_the_credit_inexact() -> None:
    """The paid days say whether every absence is known."""
    paid = _april(29, 25, known=False)

    assert not paid_month_credit(MonthCredit.TWENTY_SIXTHS, _april(30, 26), paid, 0)[1]


@pytest.mark.parametrize(
    ("by_day", "unserved", "worked"),
    [(True, True, False), (True, False, True), (False, True, True)],
)
def test_the_measures_do_not_mix(by_day: bool, unserved: bool, worked: bool) -> None:
    """One measure for a bucket."""
    message = (
        "absences_by_day, unpaid_days_unserved and worked_days_only are "
        "different measures: state one"
    )
    with pytest.raises(ValidationError, match=message):
        _permit(by_day=by_day, unserved=unserved, worked=worked)


def test_the_parental_leave_needs_a_measure() -> None:
    """The flag alone would do nothing."""
    message = "parental_leave_unserved needs a measure of the absences"
    with pytest.raises(ValidationError, match=message):
        _permit(parental=True)


@pytest.mark.parametrize(
    ("last", "hours"), [(6, "3.3333"), (7, "3.1746"), (8, "3.0159")]
)
def test_the_parental_days_run_from_the_first_to_the_last(
    last: int, hours: str
) -> None:
    """From Saturday 4 April: a holiday, then one and two of 21 working days."""
    leave = ParentalLeaveEvent(
        date(2026, 4, 4),
        date(2026, 4, last),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    result = month("logistica-trasporto-confetra", "3", leave)

    assert accrued(result)["rol"] == Decimal(hours)


def test_a_suspended_day_and_an_unpaid_one_both_leave_the_month() -> None:
    """Turismo, two days of April: 104 / 12 x 24/26 of the permits."""

    def off(day: int, *, suspends: bool) -> WorkEvent:
        return AbsenceEvent(
            date(2026, 4, day),
            Decimal(8),
            hourly_rate=Decimal(5),
            suspends_accrual=suspends,
        )

    events = off(8, suspends=False), off(9, suspends=True)
    found = accrued(month("turismo-federalberghi", "4", *events))

    assert found == {"ferie": Decimal("2.0833"), "rol": Decimal("8.0000")}
