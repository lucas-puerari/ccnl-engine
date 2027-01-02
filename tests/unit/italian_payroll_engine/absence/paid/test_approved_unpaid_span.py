"""Validation of the agreement's approved unpaid leave span."""

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.paid.models import AbsenceReason
from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_approved_unpaid_span_needs_suspended_accrual() -> None:
    """A 90-day limit is meaningful on approved leave, not free overtime hours."""
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    assert work.absence_rules is not None
    reason = next(
        r
        for r in work.absence_rules.reasons
        if r.reason == "hospital_relapse_unpaid_leave"
    )
    assert reason.longest_days == 90
    with pytest.raises(
        ValidationError, match="requires paid leave or suspended accrual"
    ):
        AbsenceReason.model_validate({
            **reason.model_dump(),
            "suspends_accrual": False,
            "hourly_base": True,
        })
