"""The withholding of ferie taken in excess against the pay of the run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.pay_item.facade import CompetencePeriod, LeaveSettlementItem
from italian_payroll_engine.period.payslip.services import check_excess_leave_within_pay


def _item(amount: str) -> LeaveSettlementItem:
    return LeaveSettlementItem(
        item_id="leave_ferie",
        competence_period=CompetencePeriod(year=2026, month=5),
        payment_date=date(2026, 5, 27),
        quantity=Decimal(1),
        amount=Decimal(amount),
        source="test",
    )


def test_more_than_the_pay_is_refused() -> None:
    """300 withheld from a pay that falls 50 short of it."""
    items = (_item("-200"), _item("80"), _item("-100"))
    with pytest.raises(OutOfScopeError) as error:
        check_excess_leave_within_pay(items, Decimal(-50))
    assert (error.value.reason, error.value.feature) == ("negative_net", "net_pay")
    assert "(300) are more than the pay of the run by 50" in str(error.value)
    assert error.value.remediation == (
        "agree with the worker how the uncovered amount is settled, or state "
        "EmploymentPeriod.recover_excess_ferie False to waive it"
    )


@pytest.mark.parametrize(
    ("amount", "pay"), [("-200", "0"), ("200", "-50"), ("0", "-50")]
)
def test_what_is_left_to_the_other_checks(amount: str, pay: str) -> None:
    """A pay that covers it, or a run that withholds no ferie."""
    check_excess_leave_within_pay((_item(amount),), Decimal(pay))
