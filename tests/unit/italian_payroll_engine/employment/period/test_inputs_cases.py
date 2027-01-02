"""What an employment period accepts, and how it names what it refuses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
)
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.refusals import assert_refused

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
            partial(
                EmploymentPeriod,
                _START,
                _END,
                uninterrupted_service_started_on=date(2026, 7, 1),
            ),
            "uninterrupted service cannot start after employment ends",
            "EmploymentPeriod.uninterrupted_service_started_on",
        ),
        (
            partial(_RESIGNED, disciplinary_dismissal=True),
            "EmploymentPeriod.disciplinary_dismissal applies only to a dismissal",
            "EmploymentPeriod.disciplinary_dismissal",
        ),
        (
            partial(_RESIGNED, dismissal_ground=DismissalGround.CLOSURE),
            (
                "EmploymentPeriod.dismissal_ground applies only to a dismissal or "
                "an incapacity resignation"
            ),
            "EmploymentPeriod.dismissal_ground",
        ),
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
    period = EmploymentPeriod(
        _START, _START, probation_until=_START, uninterrupted_service_started_on=_START
    )

    assert (
        period.ended_on,
        period.probation_until,
        period.uninterrupted_service_started_on,
    ) == (_START, _START, _START)


@pytest.mark.parametrize(
    ("build", "field"),
    [
        (partial(EmploymentPeriod, "bad"), "started_on"),  # type: ignore[arg-type]
        (
            partial(EmploymentPeriod, _START, probation_until="bad"),  # type: ignore[arg-type]
            "probation_until",
        ),
        (
            partial(EmploymentPeriod, _START, disciplinary_dismissal=1),  # type: ignore[arg-type]
            "disciplinary_dismissal",
        ),
        (
            partial(EmploymentPeriod, _START, permanent_incapacity=1),  # type: ignore[arg-type]
            "permanent_incapacity",
        ),
        (
            partial(EmploymentPeriod, _START, training_hours=Decimal(-1)),
            "training_hours",
        ),
        (
            partial(EmploymentPeriod, _START, dismissal_ground="bad"),  # type: ignore[arg-type]
            "dismissal_ground",
        ),
        (
            partial(EmploymentPeriod, _START, naspi_case="bad"),  # type: ignore[arg-type]
            "naspi_case",
        ),
    ],
)
def test_invalid_field_types_and_values_name_the_field_and_feature(
    build: Callable[[], object], field: str
) -> None:
    """Invalid values identify the field and the employment feature."""
    with pytest.raises(InvalidInputError) as error:
        build()
    assert (error.value.field, error.value.feature) == (
        f"EmploymentPeriod.{field}",
        _FEATURE,
    )


def test_zero_training_hours_are_accepted() -> None:
    """Zero means that no training extends notice."""
    assert EmploymentPeriod(
        _START, training_hours=Decimal(0)
    ).training_hours == Decimal(0)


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
