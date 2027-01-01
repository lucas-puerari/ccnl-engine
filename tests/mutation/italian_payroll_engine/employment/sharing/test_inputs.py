"""The hours of one of the two workers of a shared job."""

from __future__ import annotations

from decimal import Decimal
from functools import partial

from italian_payroll_engine.employment.sharing.inputs import SharedWeeklyHours
from tests.mutation.italian_payroll_engine.refusals import assert_refused


def test_one_worker_cannot_work_all_the_hours_of_the_job() -> None:
    """The error gives both figures and names the hours of the job."""
    assert_refused(
        partial(SharedWeeklyHours, Decimal(20), Decimal(20)),
        "SharedWeeklyHours.value must be below job_hours, the hours of both "
        "workers; got 20 of 20",
        "SharedWeeklyHours.job_hours",
        "employment_facts",
    )
