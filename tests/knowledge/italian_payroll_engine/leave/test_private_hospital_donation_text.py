"""AIOP-ARIS, 8 October 2020, Art. 33 (pp. 43-44)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import FerieDonation, LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"
_FERIE = LeaveBucket.FERIE


def test_a_free_transfer_and_unused_return_are_not_paid_twice() -> None:
    """Four days given, three used, one returned; the donor keeps 10-4+1=7 days.

    Donor movements are in the opening balance, not a fictional absence.
    The recipient takes only three of the four received days. No received day
    becomes cashable ferie. Each worker's ordinary A1 pay is €1,506.44.
    """
    donor_before = LeaveBalance(_FERIE, 2025, Decimal(120), Decimal(0))
    donor_adjusted = replace(donor_before, accrued_twelfths=Decimal(84))
    opening = PeriodState.zero()
    donor = commercio_run(
        ccnl_id=_CCNL,
        level_code="A1",
        opening=replace(
            opening,
            accrual=replace(opening.accrual, leave=LeaveAccount((donor_adjusted,))),
        ),
    )
    donation = FerieDonation(
        received=Decimal(4), used_before=Decimal(0), returned=Decimal(1)
    )
    event = LeaveTakenEvent(date(2026, 3, 10), _FERIE, Decimal(3), donation=donation)
    recipient = commercio_run(event, ccnl_id=_CCNL, level_code="A1")
    normal = commercio_run(ccnl_id=_CCNL, level_code="A1")
    left = donor.closing_state.accrual.leave.balance(_FERIE, 2025)
    assert left.residual == Decimal(7)
    assert recipient.leave_balances == normal.leave_balances
    assert donor.paid_gross == recipient.paid_gross == Decimal("1506.44")
    assert donor.payslip_lines() == recipient.payslip_lines() == normal.payslip_lines()


@pytest.mark.parametrize(
    ("received", "returned", "error"),
    [
        ("30", "1", None),
        ("31", "2", "annual limit of 30 days"),
        ("30", "0", "return the unused 1 day"),
    ],
    ids=["day-30", "day-31", "unused-must-return"],
)
def test_annual_grant_is_capped_and_all_unused_days_return(
    received: str,
    returned: str,
    error: str | None,
) -> None:
    """28 previously used + 1 in March leaves 1 of the 30 granted to return."""
    grant = FerieDonation(Decimal(received), Decimal(28), Decimal(returned))
    event = LeaveTakenEvent(date(2026, 3, 10), _FERIE, Decimal(1), donation=grant)
    if error is not None:
        with pytest.raises(InvalidInputError, match=error):
            commercio_run(event, ccnl_id=_CCNL, level_code="A1")
    else:
        assert commercio_run(
            event, ccnl_id=_CCNL, level_code="A1"
        ).paid_gross == Decimal("1506.44")
