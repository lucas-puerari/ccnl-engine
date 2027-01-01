"""The hours of one of the two workers of a shared job."""

from __future__ import annotations

from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.employment.sharing.inputs import SharedWeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.refusals import assert_refused


def test_the_worker_takes_part_of_the_job() -> None:
    """Fifteen of the thirty hours of the job."""
    shared = SharedWeeklyHours(Decimal(15), job_hours=Decimal(30))

    assert (shared.value, shared.job_hours) == (Decimal(15), Decimal(30))


@pytest.mark.parametrize("job_hours", [Decimal(15), Decimal(14)])
def test_the_job_has_more_hours_than_the_worker(job_hours: Decimal) -> None:
    """The hours of the job are those of both workers."""
    with pytest.raises(InvalidInputError, match="must be below job_hours") as error:
        SharedWeeklyHours(Decimal(15), job_hours=job_hours)
    assert error.value.field == "SharedWeeklyHours.job_hours"


@pytest.mark.parametrize(
    ("value", "job_hours"), [(Decimal(0), Decimal(30)), (Decimal(15), Decimal(200))]
)
def test_both_are_valid_weekly_hours(value: Decimal, job_hours: Decimal) -> None:
    """Each of the two is a number of hours a week can hold."""
    with pytest.raises(InvalidInputError):
        SharedWeeklyHours(value, job_hours=job_hours)


def test_one_worker_cannot_work_all_the_hours_of_the_job() -> None:
    """The error gives both figures and names the hours of the job."""
    assert_refused(
        partial(SharedWeeklyHours, Decimal(20), Decimal(20)),
        "SharedWeeklyHours.value must be below job_hours, the hours of both "
        "workers; got 20 of 20",
        "SharedWeeklyHours.job_hours",
        "employment_facts",
    )
