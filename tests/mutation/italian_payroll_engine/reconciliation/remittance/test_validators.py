"""A codice tributo is there where the account needs one, and is of the account."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.remittance.validators import (
    check_remittance_code_consistent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


@pytest.fixture(scope="module")
def result() -> PeriodResult:
    """Return a plain Commercio month.

    Returns:
        The run to check.
    """
    return commercio_run()


@pytest.mark.parametrize(
    ("code", "problem"),
    [
        (None, "has no codice tributo"),
        ("1701", "carries codice tributo 1701"),
    ],
)
def test_an_irpef_entry_without_its_code_is_a_violation(
    result: PeriodResult, code: str | None, problem: str
) -> None:
    """1701 is a credit code; IRPEF withheld always has its own."""
    entries = tuple(
        e.model_copy(update={"remittance_code": code})
        if e.account is AccountKind.ORDINARY_TAX
        else e
        for e in result.ledger_entries
    )

    violations = check_remittance_code_consistent(
        replace(result, ledger_entries=entries)
    )

    assert violations
    assert all(problem in v.message for v in violations)
    assert {v.invariant_id for v in violations} == {"remittance_code_consistent"}
