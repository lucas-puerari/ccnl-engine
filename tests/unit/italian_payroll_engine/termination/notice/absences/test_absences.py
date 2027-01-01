"""Assofarm art. 43: the notice from the 16th or the 1st, suspended by sickness.

Level 4, up to five years of service: 20 days of notice.  An act received
on Sunday 15 March 2026 starts it on Monday 16 March and it ends on 4 April;
an act of 16 March starts it on 1 April, ending on 20 April.  A sickness of
20-24 March interrupts it: five days more, it ends on 9 April.  A sickness of
14-18 March keeps it from starting: it runs from 19 March to 7 April.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.absences.rules import suspended
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.types import NoticeStart
from italian_payroll_engine.termination.notice.workdays.rules import period_of

_TWENTY = NoticeBand(
    levels=("4",), causes=(TerminationCause.DISMISSAL,), up_to_months=60, days=20
)
_START = NoticeStart.FIRST_OR_SIXTEENTH


@pytest.mark.parametrize(
    ("received_on", "absences", "first", "last", "absent"),
    [
        (date(2026, 3, 15), (), date(2026, 3, 16), date(2026, 4, 4), 0),
        (date(2026, 3, 16), (), date(2026, 4, 1), date(2026, 4, 20), 0),
        (
            date(2026, 3, 15),
            ((date(2026, 3, 20), date(2026, 3, 24)),),
            date(2026, 3, 16),
            date(2026, 4, 9),
            5,
        ),
        (
            date(2026, 3, 15),
            ((date(2026, 3, 14), date(2026, 3, 18)),),
            date(2026, 3, 19),
            date(2026, 4, 7),
            0,
        ),
        (
            date(2026, 3, 15),
            ((date(2026, 5, 1), date(2026, 5, 3)),),
            date(2026, 3, 16),
            date(2026, 4, 4),
            0,
        ),
    ],
    ids=["by_the_15th", "after_the_15th", "interrupted", "delayed", "after_it"],
)
def test_the_absences_move_the_notice(
    received_on: date,
    absences: tuple[tuple[date, date], ...],
    first: date,
    last: date,
    absent: int,
) -> None:
    """Twenty days counted outside the absences."""
    period = period_of(_TWENTY, received_on, _START, None, None, absences)

    assert (period.first_day, period.last_day, period.absent_days) == (
        first,
        last,
        absent,
    )
    assert period.counted == 20


def test_a_period_without_absences_is_unchanged() -> None:
    """No absence: the same period."""
    period = period_of(_TWENTY, date(2026, 3, 15), _START, None, None)

    assert suspended(period, ()) is period
