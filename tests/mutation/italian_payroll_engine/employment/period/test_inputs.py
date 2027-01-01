"""What an employment period accepts, and how it names what it refuses."""

from __future__ import annotations

from datetime import date
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
)
from tests.mutation.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

_START = date(2025, 3, 10)
_BEFORE = date(2025, 3, 9)
_END = date(2026, 6, 30)
_FEATURE = "employment_facts"
_RESIGNED = partial(EmploymentPeriod, _START, _END, TerminationCause.RESIGNATION)


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(EmploymentPeriod, _START, probation_until=_BEFORE),
            "probation_until (2025-03-09) must not precede started_on (2025-03-10)",
            "EmploymentPeriod.probation_until",
        ),
        (
            partial(EmploymentPeriod, _START, _BEFORE),
            "ended_on (2025-03-09) must not precede started_on (2025-03-10)",
            "EmploymentPeriod.ended_on",
        ),
        (
            partial(EmploymentPeriod, _START, ended_by=TerminationCause.DEATH),
            "EmploymentPeriod.ended_by needs ended_on",
            "EmploymentPeriod.ended_by",
        ),
        (
            partial(
                EmploymentPeriod,
                _START,
                _END,
                TerminationCause.DEATH,
                just_cause=False,
            ),
            "EmploymentPeriod.just_cause applies to a dismissal or a resignation",
            "EmploymentPeriod.just_cause",
        ),
        (
            partial(_RESIGNED, naspi_case=NaspiCase.SITE_CLOSURE),
            (
                f"EmploymentPeriod.naspi_case {NaspiCase.SITE_CLOSURE!r} does not "
                f"fit the end {TerminationCause.RESIGNATION!r}"
            ),
            "EmploymentPeriod.naspi_case",
        ),
    ],
)
def test_a_fact_that_contradicts_the_period_is_refused(
    build: Callable[[], object], message: str, field: str
) -> None:
    """The error names the fact, and says which other fact it contradicts."""
    assert_refused(build, message, field, _FEATURE)


def test_probation_and_end_may_fall_on_the_first_day() -> None:
    """A one day employment is a period."""
    period = EmploymentPeriod(_START, _START, probation_until=_START)

    assert (period.ended_on, period.probation_until) == (_START, _START)


def test_an_end_date_alone_is_refused() -> None:
    """``from_dates`` needs the hire date; the input as a whole is rejected."""
    assert_refused(
        partial(EmploymentPeriod.from_dates, None, _END),
        "ended_on (2026-06-30) requires started_on",
        None,
        _FEATURE,
    )


def test_from_dates_builds_the_period_of_the_dates() -> None:
    """No date gives no period; the dates given are kept."""
    assert EmploymentPeriod.from_dates(None, None) is None
    assert EmploymentPeriod.from_dates(_START, None) == EmploymentPeriod(_START)
    assert EmploymentPeriod.from_dates(_START, _END) == EmploymentPeriod(_START, _END)


@pytest.mark.parametrize(
    ("day", "expected"), [(date(2025, 1, 1), _START), (_END, _END)]
)
def test_a_day_is_not_clipped_before_the_hire_date(day: date, expected: date) -> None:
    """The later of the day and the hire date."""
    assert EmploymentPeriod(_START).clip_start(day) == expected
