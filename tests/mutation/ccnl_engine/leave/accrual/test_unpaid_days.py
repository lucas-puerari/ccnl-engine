"""The measures of an absence without pay on a permit bucket."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from ccnl_engine.events import AbsenceEvent, ParentalLeaveEvent, ParentalLeaveTaken
from ccnl_engine.leave.accrual.models import AccrualFacts, MonthService
from ccnl_engine.leave.accrual.rules import accrue_month
from ccnl_engine.leave.balance.models import LeaveAccount
from ccnl_engine.leave.models import LeaveRules
from ccnl_engine.leave.permit.models import PermitHours, PermitRules
from ccnl_engine.leave.types import LeaveBucket, MonthCredit
from tests.knowledge.ccnl_engine.leave.unpaid_absence_cases import accrued, month

if TYPE_CHECKING:
    from ccnl_engine.events import WorkEvent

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
)


def _permit(
    *, by_day: bool = False, parental: bool = False, unserved: bool = False
) -> PermitRules:
    return PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(120)),),
        month_credit=MonthCredit.TWENTY_SIXTHS,
        absences_by_day=by_day,
        parental_by_day=parental,
        unpaid_days_unserved=unserved,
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
        (_permit(by_day=True), "7.5000"),
        (_permit(by_day=True, parental=True), "2.5000"),
    ],
    ids=["month-rule", "unserved", "by-day", "parental-too"],
)
def test_each_measure_reads_its_own_days(permit: PermitRules, hours: str) -> None:
    """10 hours x 25/26, x 13/26, x 3/4 and x 1/4."""
    assert _hours(_FACTS, permit) == Decimal(hours)


def test_the_unserved_days_fall_back_on_the_service() -> None:
    """Facts that count no paid days keep the days served."""
    facts = replace(_FACTS, paid=None)

    assert _hours(facts, _permit(unserved=True)) == Decimal("9.6154")


def test_the_two_measures_do_not_mix() -> None:
    """One measure for a bucket."""
    with pytest.raises(ValidationError, match="two measures: state one"):
        _permit(by_day=True, unserved=True)


def test_the_parental_leave_needs_the_measure_by_day() -> None:
    """The flag alone would do nothing."""
    with pytest.raises(ValidationError, match="parental_by_day needs absences_by_day"):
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
