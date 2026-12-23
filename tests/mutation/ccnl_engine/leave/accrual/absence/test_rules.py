"""The share of the working days of a month absent without pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.leave.accrual.absence.rules import unpaid_absences, working_days
from ccnl_engine.leave.accrual.models import AccrualFacts, MonthService
from ccnl_engine.leave.accrual.rules import accrue_month
from ccnl_engine.leave.balance.models import LeaveAccount
from ccnl_engine.leave.models import LeaveRules
from ccnl_engine.leave.permit.models import PermitHours, PermitRules
from ccnl_engine.leave.types import LeaveBucket, MonthCredit

_NONE: frozenset[date] = frozenset()
_HOLIDAYS = frozenset({date(2026, 4, 6), date(2026, 4, 25)})
_EIGHT = Decimal(8)
_WEEK = tuple(date(2026, 4, 13) + timedelta(days=n) for n in range(5))


@pytest.mark.parametrize(("week", "count"), [(5, 21), (6, 24)])
def test_the_working_days_leave_the_holidays_out(week: int, count: int) -> None:
    """April 2026: Easter Monday, and 25 April on the Saturday of six days."""
    days = working_days(date(2026, 4, 17), week, _HOLIDAYS)

    assert len(days) == count
    assert (days[0], days[-1]) == (date(2026, 4, 1), date(2026, 4, 30))


def test_the_working_days_reach_the_31st() -> None:
    """31 March 2026 is a Tuesday; no day of April is counted."""
    assert working_days(date(2026, 3, 1), 5, _NONE)[-1] == date(2026, 3, 31)


@pytest.mark.parametrize(
    ("event", "share", "whole"),
    [
        (AbsenceEvent(_WEEK[0], Decimal(2)), "0.05", 0),
        (AbsenceEvent(_WEEK[0], Decimal(8)), "0.2", 1),
        (AbsenceEvent(_WEEK[0], Decimal(9)), "0.2", 1),
        (AbsenceEvent(_WEEK[0], Decimal(8), end_date=_WEEK[1]), "0.2", 0),
        (AbsenceEvent(_WEEK[0], Decimal(16), end_date=_WEEK[1]), "0.4", 2),
        (
            AbsenceEvent(_WEEK[0], Decimal(1), end_date=_WEEK[1], no_pay_due=True),
            "0.4",
            2,
        ),
        (
            AbsenceEvent(_WEEK[0], Decimal(1), end_date=_WEEK[1], working_days=1),
            "0.2",
            0,
        ),
        (AbsenceEvent(date(2026, 4, 18), Decimal(8)), "0", 0),
    ],
    ids=[
        "two-hours",
        "a-day",
        "more-than-a-day",
        "eight-hours-on-two-days",
        "two-days",
        "no-pay-due",
        "one-working-day-of-two",
        "on-a-saturday",
    ],
)
def test_an_absence_takes_its_part_of_the_days(
    event: AbsenceEvent, share: str, whole: int
) -> None:
    """Of the five days of a week, eight hours each."""
    found = unpaid_absences(_WEEK, [event], _NONE, _EIGHT)

    assert found.share == Decimal(share)
    assert found.whole == frozenset(_WEEK[:whole])


def test_the_absences_of_a_day_add_up_to_the_day() -> None:
    """Six hours twice on a day are one day; a suspended day counts once."""
    twice = [AbsenceEvent(_WEEK[1], Decimal(6))] * 2
    halves = [AbsenceEvent(_WEEK[1], Decimal(4))] * 2
    suspended = frozenset({_WEEK[1], _WEEK[3], date(2026, 4, 18)})

    assert unpaid_absences(_WEEK, twice, _NONE, _EIGHT).share == Decimal("0.2")
    assert unpaid_absences(_WEEK, halves, _NONE, _EIGHT).share == Decimal("0.2")
    assert unpaid_absences(_WEEK, twice, suspended, _EIGHT).share == Decimal("0.4")


@pytest.mark.parametrize(
    ("by_day", "employed", "accrued"),
    [(True, 30, "7.5"), (True, 21, "0"), (True, None, "0"), (False, 30, "0")],
    ids=["by-day", "hired-in-the-month", "no-employment-facts", "by-month"],
)
def test_the_month_rule_reads_the_employment_alone(
    by_day: bool, employed: int | None, accrued: str
) -> None:
    """120 hours, a quarter of April absent: 10 x 3 / 4 in a whole month."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        permits=(
            PermitRules(
                bucket=LeaveBucket.ROL,
                annual_hours=(PermitHours(hours=Decimal(120)),),
                month_credit=MonthCredit.WHOLE_MONTH,
                absences_by_day=by_day,
            ),
        ),
    )
    facts = AccrualFacts(
        year=2026,
        month=4,
        service=MonthService(served=23, days=30),
        headcount=10,
        unpaid_share=Decimal("0.25"),
    )
    if employed is not None:
        facts = replace(facts, employment=MonthService(served=employed, days=30))
    account = accrue_month(LeaveAccount(), rules, facts)

    found = {b.bucket: b.accrued for b in account.balances}
    assert found.get(LeaveBucket.ROL, Decimal(0)) == Decimal(accrued)
