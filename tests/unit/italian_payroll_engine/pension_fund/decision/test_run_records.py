"""What a run records of the fund when the enrolment is missing or stated."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.pension_fund.decision.services import (
    pension_decision,
    pension_fund_issue,
    pension_unresolved,
)
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
)
from tests.unit.italian_payroll_engine.builders import run_context

_COMMERCE = "commercio-confcommercio"


@pytest.mark.parametrize(
    ("enrolment", "unresolved"),
    [
        (None, True),
        (NoPensionFund(), False),
        (PensionFundEnrolment("FONTE", Decimal("0.0055"), tfr_to_fund=True), False),
    ],
    ids=["not-stated", "not-enrolled", "enrolled"],
)
def test_only_an_unstated_enrolment_leaves_the_run_unresolved(
    enrolment: PensionFundEnrolment | NoPensionFund | None, unresolved: bool
) -> None:
    """The issue asks for it exactly when the run is unresolved."""
    ctx = run_context(_COMMERCE, "4", pension_fund=enrolment)

    assert pension_unresolved(ctx) is unresolved
    assert (pension_fund_issue(ctx) is not None) is unresolved


def test_a_ccnl_without_a_fund_records_nothing_for_a_worker_not_enrolled() -> None:
    """With a fund it records that the worker is not in it."""
    commerce = load_ccnl(_COMMERCE)
    parameters = commerce.parameters.model_copy(update={"employer_funds": ()})
    bare = commerce.model_copy(update={"parameters": parameters})

    assert pension_decision(bare, None, 2026, unknown=False) is None
    decision = pension_decision(commerce, None, 2026, unknown=False)
    assert decision is not None
    assert decision.reason_code == "not_enrolled"
