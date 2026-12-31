"""Month-boundary notice excludes the waiting days from indemnity."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.rules import first_day, notice_period
from italian_payroll_engine.termination.notice.types import NoticeStart

_START = NoticeStart.FIFTEENTH_OR_MONTH_END


@pytest.mark.parametrize(
    ("received", "start"),
    [
        (date(2028, 2, 14), date(2028, 2, 15)),
        (date(2028, 2, 15), date(2028, 2, 29)),
        (date(2028, 2, 16), date(2028, 2, 29)),
        (date(2028, 2, 28), date(2028, 2, 29)),
        (date(2028, 2, 29), date(2028, 3, 15)),
        (date(2028, 3, 1), date(2028, 3, 15)),
    ],
)
def test_boundary_excludes_waiting_days(received: date, start: date) -> None:
    """The next boundary starts the band and only its days can be owed."""
    band = NoticeBand(levels=("1",), causes=(TerminationCause.DISMISSAL,), days=15)
    assert first_day(_START, received) == start
    period = notice_period(band, received, _START)
    assert period.first_day == start
    assert period.added_days == 0
    assert period.unworked_days(received) == 15
    assert period.unworked_days(start) == 14
    assert period.unworked_days(period.last_day) == 0


@pytest.mark.parametrize(
    "received", [date(2026, 3, 5), date(2026, 3, 6), date(2026, 3, 7)]
)
def test_first_contractual_day_of_the_following_week(received: date) -> None:
    """For a Tuesday to Friday schedule, never count Monday or waiting days."""
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (0, 10, 10, 10, 10, 0, 0))))
    start = NoticeStart.NEXT_WORKING_WEEK
    band = NoticeBand(
        levels=("1",),
        causes=(TerminationCause.DISMISSAL,),
        days=14,
        scheduled_hours=True,
        starts=start,
    )
    period = notice_period(band, received, start, work_pattern=pattern)
    assert (period.first_day, period.last_day, period.added_days) == (
        date(2026, 3, 10),
        date(2026, 3, 23),
        0,
    )
    assert period.unworked_days(received) == 14


@pytest.mark.parametrize("pattern", [None, WorkPattern(months=frozenset({3}))])
def test_unknown_pattern_has_only_an_internal_boundary(
    pattern: WorkPattern | None,
) -> None:
    """No daily schedule: the payday path will refuse to value this period."""
    assert first_day(NoticeStart.NEXT_WORKING_WEEK, date(2026, 3, 6), pattern) == date(
        2026, 3, 9
    )


def test_working_week_start_requires_a_scheduled_band() -> None:
    """Do not allow this start on a band that can price an unstated schedule."""
    with pytest.raises(ValidationError, match="requires scheduled-hour notice"):
        NoticeBand(
            levels=("1",),
            causes=(TerminationCause.DISMISSAL,),
            days=14,
            starts=NoticeStart.NEXT_WORKING_WEEK,
        )
    work = load_ccnl("energia-petrolio-confindustria").work_rules
    assert work is not None
    assert work.notice is not None
    with pytest.raises(ValidationError, match="on the scheduled-hour band"):
        type(work.notice).model_validate({
            **work.notice.model_dump(),
            "starts": "next_working_week",
        })


def test_unknown_start_is_rejected() -> None:
    """A misspelled start must not silently become day-after notice."""
    with pytest.raises(ValidationError, match="starts"):
        NoticeBand.model_validate({
            "levels": ["1"],
            "causes": ["dismissal"],
            "days": 15,
            "starts": "half",
        })
