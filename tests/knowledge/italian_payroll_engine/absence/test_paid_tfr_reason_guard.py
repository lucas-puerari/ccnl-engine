"""A paid absence cannot claim the special unpaid TFR accrual."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.paid.models import AbsenceReason, PaidShare
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


def test_paid_reason_cannot_accrue_unpaid_tfr() -> None:
    """A paid reason is neither suspended nor unpaid accrual."""
    with pytest.raises(
        ValidationError, match="tfr_accrues needs an unpaid accrual reason"
    ):
        AbsenceReason(
            reason="paid_leave",
            shares=(PaidShare(valid_from=date(2026, 1, 1), share=Decimal(1)),),
            tfr_accrues=True,
            provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
        )
