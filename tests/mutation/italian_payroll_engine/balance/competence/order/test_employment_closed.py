"""Which runs close an employment."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.run.models import PayrollRunId, RunKind


@pytest.mark.parametrize(
    ("run", "closed"),
    [
        (None, False),
        (PayrollRunId(2026, 2, RunKind.REGULAR), False),
        (PayrollRunId(2025, 3, RunKind.REGULAR), False),
        (PayrollRunId(2026, 3, RunKind.REGULAR), True),
        (PayrollRunId(2026, 3, RunKind.THIRTEENTH), False),
        (PayrollRunId(2026, 4, RunKind.TERMINATION), True),
    ],
)
def test_the_run_of_the_last_month_or_a_termination_closes(
    run: PayrollRunId | None, closed: bool
) -> None:
    """The employment ends on 5 March 2026."""
    state = EmploymentAccrualState(competence_runs=() if run is None else (run,))

    assert state.employment_closed(date(2026, 3, 5)) is closed
