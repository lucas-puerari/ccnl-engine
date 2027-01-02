"""Whole-day absence detection for actual weekly work."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SickLeaveEvent,
    SicknessEpisode,
    StudyPermitEvent,
    StudyPermitKind,
    WageSupportEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.leave.accrual.absence.weekly.rules import whole_days
from italian_payroll_engine.leave.types import LeaveBucket

_WEEK = (Decimal(8),) * 5 + (Decimal(0),) * 2
_THURSDAY = date(2026, 4, 2)
_FRIDAY = date(2026, 4, 3)
_EASTER_MONDAY = date(2026, 4, 6)
_TUESDAY = date(2026, 4, 7)


@pytest.mark.parametrize("covered", ["167.99", "168"])
def test_only_full_month_support_identifies_unworked_days(covered: str) -> None:
    """April has 22 weekdays less Easter Monday: 21 x 8 = 168 hours."""
    event = WageSupportEvent(
        _THURSDAY,
        Decimal(covered),
        Decimal(168),
        Decimal(2000),
        Decimal(12),
        Decimal(0),
    )
    expected = frozenset(
        date(2026, 4, day)
        for day in (
            1,
            2,
            3,
            7,
            8,
            9,
            10,
            13,
            14,
            15,
            16,
            17,
            20,
            21,
            22,
            23,
            24,
            27,
            28,
            29,
            30,
        )
    )
    assert whole_days((event,), _WEEK, frozenset({_EASTER_MONDAY})) == (
        expected if covered == "168" else frozenset()
    )


def test_ferie_starts_on_its_date_and_skips_days_not_worked() -> None:
    """Three days from Thursday include Tuesday, not Saturday or Easter Monday."""
    ferie = LeaveTakenEvent(_THURSDAY, LeaveBucket.FERIE, Decimal("3.5"))
    assert whole_days((ferie,), _WEEK, frozenset({_EASTER_MONDAY})) == {
        _THURSDAY,
        _FRIDAY,
        _TUESDAY,
    }
    assert not whole_days((ferie,), (Decimal(0),) * 7, frozenset())


@pytest.mark.parametrize(("hours", "expected"), [(8, 1), (7, 0)])
def test_whole_permit_or_paid_absence_hours_remove_a_day(
    hours: int, expected: int
) -> None:
    """A full day of leave is not worked; a shorter absence leaves work possible."""
    permit = LeaveTakenEvent(_FRIDAY, LeaveBucket.ROL, Decimal(hours))
    paid = AbsenceEvent(_FRIDAY, Decimal(hours), no_pay_due=False)
    insured = DisabilityPermitEvent((), hours=(LeaveHours(_FRIDAY, Decimal(hours)),))
    for event in (permit, paid, insured):
        assert len(whole_days((event,), _WEEK, frozenset())) == expected


def test_whole_days_reported_on_a_six_day_basis_cover_a_five_day_week() -> None:
    """The precise hour count is immaterial when the full days are stated."""
    monday = date(2026, 4, 13)
    event = AbsenceEvent(
        monday,
        Decimal(37),
        end_date=date(2026, 4, 18),
        no_pay_due=False,
        working_days=6,
    )
    assert len(whole_days((event,), _WEEK, frozenset())) == 5


def test_individually_dated_whole_permit_days_remove_work() -> None:
    """Use the whole-day dates as stated rather than spreading them over a week."""
    event = DisabilityPermitEvent((_THURSDAY, _TUESDAY))
    assert whole_days((event,), _WEEK, frozenset()) == {_THURSDAY, _TUESDAY}


# Monday to Thursday of eight hours, a Friday of four.
_SHORT_FRIDAY = (Decimal(8),) * 4 + (Decimal(4), Decimal(0), Decimal(0))
_CHILD = date(2025, 6, 1)
_APRIL_30 = date(2026, 4, 30)
_MAY_2 = date(2026, 5, 2)
_ACROSS_MAY = {_APRIL_30, date(2026, 5, 1), _MAY_2}


@pytest.mark.parametrize(
    ("event", "expected"),
    [
        (SicknessEpisode("flu", _APRIL_30, _MAY_2), _ACROSS_MAY),
        (MaternityLeaveEvent(_APRIL_30, _MAY_2), _ACROSS_MAY),
        (
            ParentalLeaveEvent(_APRIL_30, _MAY_2, _CHILD, ParentalLeaveTaken(0, 0, 0)),
            _ACROSS_MAY,
        ),
        (ExtraordinaryLeaveEvent(_APRIL_30, _MAY_2), _ACROSS_MAY),
        (MilitaryRecallEvent(_APRIL_30, _MAY_2), _ACROSS_MAY),
        (WorkInjuryEvent(_APRIL_30, _MAY_2), _ACROSS_MAY),
        (SickLeaveEvent(_APRIL_30, Decimal(10)), {_APRIL_30}),
        (SickLeaveEvent(_APRIL_30, Decimal(10), sick_days=3), _ACROSS_MAY),
        (DisabilityPermitEvent((_THURSDAY, _TUESDAY)), {_THURSDAY, _TUESDAY}),
        (PaternityLeaveEvent((_THURSDAY, _TUESDAY)), {_THURSDAY, _TUESDAY}),
        (GenderViolenceLeaveEvent((_THURSDAY, _TUESDAY)), {_THURSDAY, _TUESDAY}),
        (object(), set()),
    ],
    ids=[
        "sickness",
        "maternity",
        "parental",
        "extraordinary",
        "military",
        "injury",
        "one-sick-day",
        "three-sick-days",
        "disability",
        "paternity",
        "gender-violence",
        "not-an-absence",
    ],
)
def test_dated_absences_cover_their_first_and_last_day(
    event: object, expected: set[date]
) -> None:
    """A spell from Thursday 30 April to Saturday 2 May holds all three dates."""
    assert whole_days((event,), _SHORT_FRIDAY, frozenset()) == expected


def _hourly(kind: str, day: date, hours: str) -> object:
    part = (LeaveHours(day, Decimal(hours)),)
    if kind == "study":
        return StudyPermitEvent(day, StudyPermitKind.RIGHT_TO_STUDY, Decimal(hours))
    if kind == "disability":
        return DisabilityPermitEvent((), hours=part)
    if kind == "gender-violence":
        return GenderViolenceLeaveEvent(hours=part)
    if kind == "nursing":
        return NursingRestEvent(part, _CHILD)
    return HourlyParentalLeaveEvent(
        part, _CHILD, ParentalLeaveTaken(0, 0, 0), Decimal(8)
    )


@pytest.mark.parametrize(
    "kind", ["study", "disability", "gender-violence", "nursing", "parental"]
)
@pytest.mark.parametrize(
    ("day", "hours", "whole"),
    [
        (_FRIDAY, "4", True),
        (_FRIDAY, "3.5", False),
        (_THURSDAY, "7.5", False),
        (_THURSDAY, "8", True),
    ],
    ids=["whole-friday", "part-friday", "part-thursday", "whole-thursday"],
)
def test_permit_hours_remove_a_day_only_when_they_fill_its_schedule(
    kind: str, day: date, hours: str, *, whole: bool
) -> None:
    """Four hours are the whole short Friday but half of a Thursday."""
    event = _hourly(kind, day, hours)
    assert whole_days((event,), _SHORT_FRIDAY, frozenset()) == (
        {day} if whole else set()
    )


def test_two_half_day_permits_on_one_date_fill_it() -> None:
    """Four hours of study and four of disability leave cover the eight."""
    events = (
        _hourly("study", _THURSDAY, "4"),
        _hourly("disability", _THURSDAY, "4"),
    )
    assert whole_days(events, _SHORT_FRIDAY, frozenset()) == {_THURSDAY}


@pytest.mark.parametrize(
    ("quantity", "bucket", "expected"),
    [
        ("0.5", LeaveBucket.FERIE, set()),
        ("1", LeaveBucket.FERIE, {_THURSDAY}),
        ("11", LeaveBucket.ROL, {_THURSDAY}),
        ("12", LeaveBucket.ROL, {_THURSDAY, _FRIDAY}),
    ],
)
def test_taken_leave_counts_days_or_the_hours_of_each_day(
    quantity: str, bucket: LeaveBucket, expected: set[date]
) -> None:
    """Twelve hours fill Thursday (8) and Friday (4); eleven only Thursday."""
    leave = LeaveTakenEvent(_THURSDAY, bucket, Decimal(quantity))
    assert whole_days((leave,), _SHORT_FRIDAY, frozenset()) == expected


def test_a_one_hour_day_is_a_scheduled_day_of_leave() -> None:
    """A single day of ferie takes a Thursday of one hour, not the Friday."""
    week = (Decimal(1),) * 5 + (Decimal(0),) * 2
    leave = LeaveTakenEvent(_THURSDAY, LeaveBucket.FERIE, Decimal(1))
    assert whole_days((leave,), week, frozenset()) == {_THURSDAY}


# Monday 13 to Saturday 18 April with a holiday on Wednesday the 15th:
# four scheduled days of 8, 8, 8 and 4 hours.
_MONDAY_13 = date(2026, 4, 13)
_SATURDAY_18 = date(2026, 4, 18)
_HOLIDAY = frozenset({date(2026, 4, 15)})
_HELD = {_MONDAY_13, date(2026, 4, 14), date(2026, 4, 16), date(2026, 4, 17)}


@pytest.mark.parametrize(
    ("hours", "suspends", "unpaid", "days", "whole"),
    [
        ("1", True, False, None, True),
        ("1", False, True, None, True),
        ("1", False, False, 4, True),
        ("1", False, False, 3, False),
        ("28", False, False, None, True),
        ("27", False, False, None, False),
    ],
    ids=[
        "suspends",
        "unpaid",
        "all-days-stated",
        "one-day-short",
        "all-hours",
        "one-hour-short",
    ],
)
def test_an_absence_over_a_week_with_a_holiday(
    hours: str,
    days: int | None,
    *,
    suspends: bool,
    unpaid: bool,
    whole: bool,
) -> None:
    """Any one of the four reasons makes the four scheduled days whole."""
    event = AbsenceEvent(
        _MONDAY_13,
        Decimal(hours),
        end_date=_SATURDAY_18,
        suspends_accrual=suspends,
        no_pay_due=unpaid,
        working_days=days,
    )
    assert whole_days((event,), _SHORT_FRIDAY, _HOLIDAY) == (_HELD if whole else set())


def test_one_paid_hour_without_a_day_count_leaves_the_day_worked() -> None:
    """No stated working days means none, not one."""
    event = AbsenceEvent(_THURSDAY, Decimal(1), no_pay_due=False)
    assert whole_days((event,), _SHORT_FRIDAY, frozenset()) == frozenset()
