"""Travel rule models support receipt-only reimbursement clauses."""

from __future__ import annotations

from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance


def test_documented_refunds_do_not_need_a_daily_allowance() -> None:
    """Accept receipts-only clauses without inventing a flat allowance."""
    rules = CcnlTravelAllowance.model_validate({
        "documented_refunds": {"recalled_from_leave": {"status": "assumed"}}
    })
    assert tuple(rules.documented_refunds) == ("recalled_from_leave",)
    assert not rules.bands
    assert rules.quotas is None
