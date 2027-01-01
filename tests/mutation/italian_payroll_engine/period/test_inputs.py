"""The weekly rest days of a month input fall in its run month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)
from tests.mutation.italian_payroll_engine.refusals import assert_refused

_MARCH = period(commercio_l4(), 3)


def _with_rest_day(day: date) -> PeriodInput:
    return replace(_MARCH, facts=PeriodFacts(weekly_rest_days=frozenset({day})))


def test_a_rest_day_of_the_run_month_is_accepted() -> None:
    """The last Sunday of March."""
    accepted = _with_rest_day(date(2026, 3, 29))

    assert accepted.facts.weekly_rest_days == frozenset({date(2026, 3, 29)})


def test_a_rest_day_of_another_month_is_refused() -> None:
    """The error names the field and the day."""
    assert_refused(
        lambda: _with_rest_day(date(2026, 4, 5)),
        "PeriodFacts.weekly_rest_days must be dates in the run month; got "
        "datetime.date(2026, 4, 5)",
        "PeriodFacts.weekly_rest_days",
        "period_input",
    )
