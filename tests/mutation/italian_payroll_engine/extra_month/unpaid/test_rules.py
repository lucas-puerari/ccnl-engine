"""The days without pay an accrual clause takes off the extra months."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.absence.paid.models import AbsenceReason, PaidShare
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.extra_month.days.rules import twenty_sixths
from italian_payroll_engine.extra_month.qualification.services import (
    month_accrual_rule,
    unknown_accrual_days,
)
from italian_payroll_engine.extra_month.unpaid.rules import (
    deducts_unpaid_periods,
    unpaid_days,
    unplaced_days,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_HOTEL = load_ccnl("turismo-federalberghi")
#: Metalmeccanico art. 7 has no such sentence.
_SILENT = load_ccnl("metalmeccanico-federmeccanica")
_HIRED = date(2024, 1, 1)


def _worker(hours: int = 40, week_days: int | None = None) -> Employment:
    return Employment(
        ccnl_id="turismo-federalberghi",
        level_code="4",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_HIRED, None),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        full_time_week_days=week_days,
    )


def _absent(first: date, last: date, hours: str) -> AbsenceEvent:
    return AbsenceEvent(first, Decimal(hours), end_date=last, hourly_rate=Decimal(5))


def _days(first: date, last: date) -> frozenset[date]:
    return frozenset(first + timedelta(days=n) for n in range((last - first).days + 1))


_WEEK = (date(2026, 4, 13), date(2026, 4, 17))
_DAY = (date(2026, 4, 8), date(2026, 4, 8))


@pytest.mark.parametrize(
    ("span", "hours", "worker", "found"),
    [
        (_WEEK, "40", _worker(), _days(*_WEEK)),
        (_WEEK, "39.99", _worker(), frozenset()),
        (_WEEK, "20", _worker(20), _days(*_WEEK)),
        (_DAY, "8", _worker(), _days(*_DAY)),
        (_DAY, "6.66", _worker(), frozenset()),
        (_DAY, "6.66", _worker(week_days=6), _days(*_DAY)),
        (
            (date(2026, 4, 1), date(2026, 4, 30)),
            "168",
            _worker(),
            _days(date(2026, 4, 1), date(2026, 4, 30)),
        ),
    ],
    ids=["week", "hours", "part-time", "day", "part-day", "six-days", "month"],
)
def test_the_days_absent_whole(
    span: tuple[date, date], hours: str, worker: Employment, found: frozenset[date]
) -> None:
    """The hours of the worker's own day tell a day from some hours."""
    assert unpaid_days([_absent(*span, hours)], _HOTEL, worker) == found


def test_two_months_are_read_apart() -> None:
    """A strike day of April and one of May are both found."""
    may = date(2026, 5, 6)
    events = [_absent(*_DAY, "8"), _absent(may, may, "8")]

    assert unpaid_days(events, _HOTEL, _worker()) == {_DAY[0], may}


def test_a_ccnl_without_the_clause_leaves_the_caller_to_say() -> None:
    """No day is taken off, and an unstated suspension stays unknown."""
    events = [_absent(*_DAY, "8")]

    assert not deducts_unpaid_periods(None)
    assert not deducts_unpaid_periods(_SILENT)
    assert unpaid_days(events, None, _worker()) == frozenset()
    assert unpaid_days(events, _SILENT, _worker()) == frozenset()
    assert unknown_accrual_days(events, _SILENT, _worker()) == {_DAY[0]}
    assert unknown_accrual_days(events, None, _worker()) == {_DAY[0]}


def test_the_clause_leaves_nothing_unknown() -> None:
    """The words decide: the caller is not asked for the suspension."""
    assert deducts_unpaid_periods(_HOTEL)
    asked = unknown_accrual_days([_absent(*_DAY, "8")], _HOTEL, _worker())
    assert asked == frozenset()
    assert month_accrual_rule(_HOTEL).unpaid_deducted
    assert not month_accrual_rule(_SILENT).unpaid_deducted


@pytest.mark.parametrize(
    ("first", "last", "excluded", "deducted", "share"),
    [
        (date(2026, 2, 1), date(2026, 2, 28), 1, True, 25),
        (date(2026, 2, 1), date(2026, 2, 28), 1, False, 23),
        (date(2026, 7, 1), date(2026, 7, 31), 1, True, 25),
        (date(2026, 7, 1), date(2026, 7, 31), 1, False, 26),
        (date(2026, 4, 16), date(2026, 4, 30), 0, True, 13),
        (date(2026, 4, 16), date(2026, 4, 30), 1, True, 12),
        (date(2026, 7, 1), date(2026, 7, 30), 1, True, 25),
        (date(2026, 7, 1), date(2026, 7, 31), 27, True, 0),
    ],
    ids=[
        "february",
        "february-days-served",
        "july",
        "july-days-served",
        "hired",
        "hired-and-absent",
        "left-on-the-30th",
        "never-below-zero",
    ],
)
def test_a_day_absent_is_a_twenty_sixth(
    first: date, last: date, excluded: int, deducted: bool, share: int
) -> None:
    """The month less a day each, or the days served over twenty-six."""
    working = [d for d in sorted(_days(first, last)) if d.weekday() < 6]
    length = {2: 28, 4: 30, 7: 31}[first.month]
    found = twenty_sixths(
        first, last, length, frozenset(working[:excluded]), deducted=deducted
    )

    assert found == Decimal(share) / 26


@pytest.mark.parametrize(
    ("hours", "days", "asked"),
    [
        ("39", None, True),
        ("8", None, True),
        ("7", None, False),
        ("40", None, False),
        ("8", 4, True),
        ("8", 5, False),
    ],
)
def test_whole_days_not_said_which_are_asked(
    hours: str, days: int | None, *, asked: bool
) -> None:
    """A week absent for a day of hours or more, not for all of its five."""
    event = replace(_absent(*_WEEK, hours), working_days=days)

    found = unplaced_days([event], _HOTEL, _worker())

    assert found == (_days(*_WEEK) if asked else frozenset())


def test_a_stated_suspension_is_not_asked_again() -> None:
    """Whatever it says, the caller has said it."""
    for stated in (True, False):
        event = replace(_absent(*_WEEK, "39"), suspends_accrual=stated)
        assert unplaced_days([event], _HOTEL, _worker()) == frozenset()


def test_the_days_of_two_absences_not_said_which_are_all_asked() -> None:
    """A day of hours in April and one in May: both stay unknown."""
    april = _absent(date(2026, 4, 13), date(2026, 4, 17), "8")
    may = _absent(date(2026, 5, 11), date(2026, 5, 15), "8")

    found = unplaced_days([april, may], _HOTEL, _worker())

    assert found == _days(*_WEEK) | _days(date(2026, 5, 11), date(2026, 5, 15))


def test_an_absence_the_ccnl_pays_in_part_is_not_unpaid() -> None:
    """A reason with a paid share keeps a right to the pay."""
    work = _HOTEL.work_rules
    assert work is not None
    assert work.absence_rules is not None
    provenance = work.absence_rules.provenance
    assert provenance is not None
    share = PaidShare(valid_from=date(2026, 1, 1), share=Decimal("0.5"))
    reason = AbsenceReason(reason="half_paid", shares=(share,), provenance=provenance)
    rules = work.absence_rules.model_copy(update={"reasons": (reason,)})
    ccnl = _HOTEL.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": rules})}
    )
    event = replace(_absent(*_DAY, "8"), reason="half_paid")

    assert unpaid_days([event], ccnl, _worker()) == frozenset()


def test_the_day_of_a_month_is_as_long_as_on_its_first_day() -> None:
    """172 hours a month on 1 April, 86 from the 2nd: 5 hours are not a day."""
    series = _HOTEL.parameters.hourly_divisor
    old = series.periods[-1]
    first = old.model_copy(update={"valid_until": date(2026, 4, 2)})
    then = old.model_copy(update={"valid_from": date(2026, 4, 2), "value": Decimal(86)})
    divisor = series.model_copy(update={"periods": (first, then)})
    parameters = _HOTEL.parameters.model_copy(update={"hourly_divisor": divisor})
    ccnl = _HOTEL.model_copy(update={"parameters": parameters})
    worker = replace(_worker(), weekly_hours=None, full_time_weekly_hours=None)

    assert unpaid_days([_absent(*_DAY, "5")], ccnl, worker) == frozenset()
