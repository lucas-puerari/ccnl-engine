"""A regular run outside the months of the employment is reported."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.reconciliation.lifecycle.validators import (
    check_run_within_employment,
)
from italian_payroll_engine.reconciliation.transition.validators import run_id_of
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
    RunFacts,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import ResultBuilder


def test_the_violation_names_the_run_and_the_employment() -> None:
    """A run before a hire of 2030."""
    result = ResultBuilder().build()
    facts = RunFacts(employment_period=EmploymentPeriod(date(2030, 1, 1)))

    assert check_run_within_employment(result, facts) == [
        ReconciliationViolation(
            InvariantCode.RUN_WITHIN_EMPLOYMENT,
            f"regular run '{run_id_of(result)}' is outside the employment "
            "2030-01-01 to None",
        )
    ]
