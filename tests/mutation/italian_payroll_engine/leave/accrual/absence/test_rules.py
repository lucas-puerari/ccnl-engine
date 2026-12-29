"""The share of the working days of a month absent without pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.leave.accrual.abolished.rules import festivities_served
from italian_payroll_engine.leave.accrual.absence.rules import (
    unpaid_absences,
    working_days,
)
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.rules import accrue_month
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit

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
    ],
    ids=[
        "two-hours",
        "a-day",
        "more-than-a-day",
        "eight-hours-on-two-days",
        "two-days",
        "no-pay-due",
        "one-working-day-of-two",
    ],
)
def test_an_absence_takes_its_part_of_the_days(
    event: AbsenceEvent, share: str, whole: int
) -> None:
    """Of the five days of a week, eight hours each."""
    found = unpaid_absences(_WEEK, [event], _NONE, _EIGHT)

    assert found.share == Decimal(share)
    assert found.whole == frozenset(_WEEK[:whole])


_SATURDAY, _SUNDAY = date(2026, 4, 18), date(2026, 4, 19)
_TWO_WEEKS = _WEEK + tuple(day + timedelta(days=7) for day in _WEEK)


@pytest.mark.parametrize(
    ("event", "whole"),
    [
        (AbsenceEvent(_WEEK[4], Decimal(16), end_date=_TWO_WEEKS[5]), True),
        (AbsenceEvent(_WEEK[4], Decimal(8), end_date=_TWO_WEEKS[5]), False),
        (AbsenceEvent(_SATURDAY, Decimal(16), end_date=_SUNDAY), True),
        (AbsenceEvent(_SATURDAY, Decimal(17), end_date=_SUNDAY), True),
        (AbsenceEvent(_SATURDAY, Decimal(15), end_date=_SUNDAY), False),
        (
            AbsenceEvent(_SATURDAY, Decimal(1), end_date=_SUNDAY, no_pay_due=True),
            True,
        ),
    ],
    ids=[
        "friday-to-monday",
        "a-day-of-the-two",
        "the-week-end",
        "more-than-the-week-end",
        "short-of-the-week-end",
        "no-pay-due",
    ],
)
def test_the_rest_days_inside_an_absence_of_whole_days(
    event: AbsenceEvent, whole: bool
) -> None:
    """Without pay with the days around them; no share of the working days."""
    found = unpaid_absences(_TWO_WEEKS, [event], _NONE, _EIGHT)

    assert found.whole == (frozenset(event.days) if whole else _NONE)


@pytest.mark.parametrize(("hours", "whole"), [("13.32", 0), ("13.33", 2), ("13.34", 2)])
def test_the_hours_of_whole_days_are_read_to_the_cent(hours: str, whole: int) -> None:
    """Two days of 6 hours and 40 minutes: 13.33 hours are both of them."""
    event = AbsenceEvent(_WEEK[0], Decimal(hours), end_date=_WEEK[1])
    found = unpaid_absences(_WEEK, [event], _NONE, Decimal(40) / 6)

    assert found.whole == frozenset(_WEEK[:whole])


@pytest.mark.parametrize(("absent", "served"), [(False, 2), (True, 0)])
def test_a_festivity_on_a_sunday_of_a_month_without_pay(
    absent: bool, served: int
) -> None:
    """June 2025: Corpus Domini on the 19th, Santi Pietro e Paolo on a Sunday."""
    june = date(2025, 6, 1)
    leave = AbsenceEvent(june, Decimal(160), end_date=date(2025, 6, 30))
    days = working_days(june, 5, frozenset({date(2025, 6, 2)}))
    found = unpaid_absences(days, [leave] if absent else [], _NONE, _EIGHT)

    assert festivities_served(june, None, found.whole) == served


def test_one_absence_does_not_reach_the_rest_days_of_another() -> None:
    """Friday and Monday absent, each by itself: the week-end keeps its pay."""
    alone = [AbsenceEvent(day, _EIGHT) for day in (_WEEK[4], _TWO_WEEKS[5])]
    found = unpaid_absences(_TWO_WEEKS, alone, _NONE, _EIGHT)

    assert found.whole == {_WEEK[4], _TWO_WEEKS[5]}


def test_a_month_absent_on_its_working_days_is_without_pay() -> None:
    """Every working day of April stated by itself: the 30 days are absent."""
    days = working_days(date(2026, 4, 1), 5, _HOLIDAYS)
    found = unpaid_absences(
        days, [AbsenceEvent(day, _EIGHT) for day in days], _NONE, _EIGHT
    )

    assert found.share == 1
    assert found.whole == {date(2026, 4, 1) + timedelta(days=n) for n in range(30)}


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
