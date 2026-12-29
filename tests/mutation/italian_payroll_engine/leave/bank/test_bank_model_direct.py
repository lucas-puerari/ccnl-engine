"""Direct checks of incompatible bank payout clocks."""

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.bank.models import OvertimeBank
from italian_payroll_engine.leave.types import LeaveBucket


def test_individual_deadline_cannot_also_pay_at_year_end() -> None:
    """The two payout clocks cannot coexist on an own bank account."""
    own = OvertimeBank(bucket=LeaveBucket.BANCA_ORE, individual_deadline=True)
    assert own.deadline is None
    provenance = load_ccnl("autoscuole-unasca").work_rules
    assert provenance is not None
    assert provenance.leave_rules is not None
    fixed = provenance.leave_rules.banked_overtime
    assert fixed is not None
    assert fixed.year_end is not None
    with pytest.raises(
        ValidationError, match="an individual deadline has no fixed year-end payout"
    ):
        OvertimeBank(
            bucket=LeaveBucket.BANCA_ORE,
            year_end=fixed.year_end,
            individual_deadline=True,
        )
