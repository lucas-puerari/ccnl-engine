"""The hours of one of the two workers of a shared job."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import SharedWeeklyHours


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
