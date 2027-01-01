"""The weekly rest day cannot be a day the worker works."""

from __future__ import annotations

from decimal import Decimal
from functools import partial

from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.rest_day.inputs import check_rest_day
from tests.mutation.italian_payroll_engine.refusals import assert_refused

_MONDAY_TO_SATURDAY = WorkPattern(weekday_hours=(*(Decimal(6),) * 6, Decimal(0)))


def test_a_rest_day_with_hours_worked_is_refused() -> None:
    """The error gives the day and its hours."""
    assert_refused(
        partial(check_rest_day, "saturday", _MONDAY_TO_SATURDAY),
        "Employment.weekly_rest_day is saturday, a day the work_pattern states "
        "6 hours worked on",
        "Employment.weekly_rest_day",
        "employment_facts",
    )
