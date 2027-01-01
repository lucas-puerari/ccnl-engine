"""The parts of a placed fixed term and the level each day of a run is at."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.errors import (
    InvalidInputError,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def test_a_ccnl_without_the_clause_refuses_it() -> None:
    """Commercio sets no entry pay of a fixed term."""
    with pytest.raises(
        InvalidInputError,
        match=r"^commercio-confcommercio sets no entry pay of a fixed",
    ) as error:
        commercio_run(
            contract_type=FixedTerm(renewals=0, planned_months=12, entry_pay=True),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )
    assert (error.value.field, error.value.feature) == (
        "FixedTerm.entry_pay",
        "base_salary",
    )
