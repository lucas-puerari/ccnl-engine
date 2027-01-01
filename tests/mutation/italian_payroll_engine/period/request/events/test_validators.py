"""The whole of what a run or a plan says about events that do not fit."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.insured.inputs import PaternityLeaveEvent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.request.events.validators import (
    event_errors,
    once_per_employment_errors,
    paternity_errors,
)
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.working_time.inputs import OvertimeEvent

_DAY = date(2026, 3, 31)


def test_two_settlements_of_an_open_employment_are_each_explained() -> None:
    """Settled once, and there is no end to settle."""
    event = TerminationTFREvent(_DAY)
    no_end = (
        "TerminationTFREvent of 2026-03-31: the employment has no end "
        "(EmploymentPeriod.ended_on), so there is no TFR to settle"
    )

    errors = event_errors((event, event), EmploymentPeriod(date(2026, 1, 1)))

    assert errors == (
        (
            "2 TerminationTFREvent in one run: an employment is settled once, "
            "state the settlement once"
        ),
        no_end,
        no_end,
    )


def test_a_settlement_away_from_the_end_gives_the_end() -> None:
    """The settlement is dated on the end of the employment."""
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 4, 30))

    assert event_errors((TerminationTFREvent(_DAY),), period) == (
        (
            "TerminationTFREvent of 2026-03-31: the employment ends on 2026-04-30; "
            "the settlement is dated on the end, even when paid later"
        ),
    )


def test_work_before_the_hire_is_named_by_its_event() -> None:
    """The kind of event, its day and the span of the employment."""
    event = OvertimeEvent(_DAY, Decimal(2))

    assert event_errors((event,), EmploymentPeriod(date(2026, 4, 1))) == (
        (
            "OvertimeEvent of 2026-03-31 is outside the employment (2026-04-01 "
            "to None): no work is owed on that day"
        ),
    )


def test_a_later_part_of_a_leave_that_repeats_days_is_explained_twice() -> None:
    """It neither counts the three days before it nor may pay them again."""
    first = PaternityLeaveEvent(tuple(date(2026, 2, d) for d in (9, 10, 11)))
    again = PaternityLeaveEvent(tuple(date(2026, 2, d) for d in (10, 11, 12)))

    assert paternity_errors((first, again)) == (
        (
            f"PaternityLeaveEvent of {again.event_date}: an earlier part of the "
            "leave holds 3 day(s), and days_taken_before states 0; a part counts "
            "the days before it"
        ),
        (
            f"PaternityLeaveEvent of {again.event_date}: 2 day(s) from 2026-02-10 "
            "are in another paternity event; a day of leave is paid once"
        ),
    )


def test_a_settlement_stated_in_two_runs_of_a_plan_is_refused() -> None:
    """One reason, with the count."""
    event = TerminationTFREvent(_DAY)

    assert once_per_employment_errors((event, event)) == (
        (
            "2 TerminationTFREvent in the runs of the plan: an employment is "
            "settled once, state it in one run"
        ),
    )
