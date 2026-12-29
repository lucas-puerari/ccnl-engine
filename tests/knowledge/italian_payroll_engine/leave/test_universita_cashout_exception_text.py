"""University CCNL 18 January 2024 Art. 95(15) and declaration 7, pp. 112-113.

For a Collaboratore in March 2026, 26 / 12 days accrue; the existing
by-30 absence-day divisor prices (1,949.99 + 182.26) * 26 / 360 =
EUR 154.00 (derived daily valuation, not a quoted cashout rate).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-aran")


def _cashout(eligible: bool | None) -> tuple[Decimal, bool]:
    result = commercio_run(
        ccnl_id="universita-aran",
        level_code="COLLABORATORE",
        employment_period=EmploymentPeriod(
            date(2026, 3, 1),
            date(2026, 3, 31),
            ended_by=TerminationCause.RESIGNATION,
            leave_cashout_eligible=eligible,
        ),
    )
    paid = sum(
        (
            i.amount
            for i in result.pay_items
            if str(i.item_id).startswith("leave_ferie_")
        ),
        Decimal(0),
    )
    issue = any(
        i.code == "leave_cashout_eligibility_not_declared" for i in result.issues
    )
    return paid, issue


def test_cashout_requires_employer_certification() -> None:
    """Only a declared impossibility not attributable to the worker pays."""
    assert _cashout(None) == (Decimal(0), True)
    assert _cashout(False) == (Decimal(0), True)
    assert _cashout(True) == (Decimal("154.00"), False)
