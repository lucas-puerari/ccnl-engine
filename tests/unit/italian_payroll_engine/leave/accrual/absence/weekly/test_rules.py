"""Whole-day absence detection for actual weekly work."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    LeaveHours,
    LeaveTakenEvent,
)
from italian_payroll_engine.leave.accrual.absence.weekly.rules import whole_days
from italian_payroll_engine.leave.types import LeaveBucket

_WEEK = (Decimal(8),) * 5 + (Decimal(0),) * 2
_THURSDAY = date(2026, 4, 2)
_FRIDAY = date(2026, 4, 3)
_EASTER_MONDAY = date(2026, 4, 6)
_TUESDAY = date(2026, 4, 7)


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
