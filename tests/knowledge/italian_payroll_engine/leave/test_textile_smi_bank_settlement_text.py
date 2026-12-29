"""SMI art. 37 (signed 2022 PDF p. 57): unspent bank hours.

Two hours banked in 2026 can be rested through 2027, then monetised.
At level 3 the December 2027 ordinary hour is EUR 1,899.25 / 173;
two hours pay EUR 21.96, not the 2026 rate of EUR 21.42.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_two_unrested_hours_are_paid_in_the_following_december() -> None:
    """The ordinary hours cannot be monetised a year too early."""
    previous = LeaveBalance(LeaveBucket.BANCA_ORE, 2026, Decimal(24), Decimal(0))
    november = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2027,
        month=11,
        opening_state=fresh_tax_year(2027, leave_balances=(previous,)),
    )
    december = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2027,
        month=12,
        opening_state=fresh_tax_year(2027, leave_balances=(previous,)),
    )
    assert [
        i.amount for i in november.pay_items if "leave_banca_ore" in i.item_id
    ] == []
    assert [i.amount for i in december.pay_items if "leave_banca_ore" in i.item_id] == [
        Decimal("21.96")
    ]
