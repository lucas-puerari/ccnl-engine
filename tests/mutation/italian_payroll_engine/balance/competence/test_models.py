"""What the accrual state counts and refuses."""

from __future__ import annotations

from datetime import date
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.run.models import PayrollRunId
from tests.mutation.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

_RUNS = tuple(
    PayrollRunId.parse(text)
    for text in (
        "2026-01-regular",
        "2026-02-regular",
        "2026-03-regular",
        "2026-06-fourteenth",
        "2026-12-thirteenth",
        "2027-01-regular",
    )
)


def test_the_regular_months_and_extra_months_of_a_year_are_told_apart() -> None:
    """Three months closed in 2026, and the fourteenth and thirteenth paid."""
    state = EmploymentAccrualState(competence_runs=_RUNS)

    assert state.regular_months(2026) == 3
    assert state.extra_months_paid(2026) == _RUNS[3:5]


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(
                EmploymentAccrualState,
                inps_bases=(InpsBaseYtd(2027), InpsBaseYtd(2026)),
            ),
            ("inps_bases must hold one base per year, in year order; got [2027, 2026]"),
            "EmploymentAccrualState.inps_bases",
        ),
        (
            partial(
                EmploymentAccrualState,
                entry_absence_days=(date(2026, 1, 2), date(2026, 1, 2)),
            ),
            "entry_absence_days must be distinct days, in day order",
            "EmploymentAccrualState.entry_absence_days",
        ),
    ],
)
def test_records_out_of_order_or_repeated_are_refused(
    build: Callable[[], object], message: str, field: str
) -> None:
    """The error names the record of the state."""
    assert_refused(build, message, field, "accrual_state")
