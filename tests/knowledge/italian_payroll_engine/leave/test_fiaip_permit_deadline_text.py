"""FIAIP Art. 105 (p. 71): December pays, unless the parties agree to carry.

Level IV is EUR 1,782.68 in December 2026 and EUR 1,872.68 in June 2027.
Art. 161 values each hour at 1/168: 32 hours pay 339.56 in December;
22 hours remaining after the carry pay 245.23 in June.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodInput
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE


@pytest.mark.census("agenti-immobiliari-fiaip")
@pytest.mark.parametrize(
    ("year", "month", "carry", "accrued", "taken", "expected"),
    [
        (2026, 11, None, 352, 0, []),
        (2026, 12, None, 352, 0, [Decimal("339.56")]),
        (2026, 12, True, 352, 0, []),
        (2027, 5, True, 384, 120, []),
        (2027, 6, True, 384, 120, [Decimal("245.23")]),
    ],
)
def test_unused_ex_festivita_are_paid_unless_carry_is_agreed(
    year: int,
    month: int,
    carry: bool | None,
    accrued: int,
    taken: int,
    expected: list[Decimal],
) -> None:
    """The December and June payrolls settle the remaining hours."""
    balance = LeaveBalance(
        LeaveBucket.EX_FESTIVITA, 2026, Decimal(accrued), Decimal(taken)
    )
    state = PeriodState.zero()
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="agenti-immobiliari-fiaip",
                level_code="IV",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
            ),
            employer=replace(EMPLOYER, permit_carryover=carry),
            opening_state=replace(
                state, accrual=replace(state.accrual, leave=LeaveAccount((balance,)))
            ),
        )
    )
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("leave_ex_")
    ] == expected
    assert "permit_carryover_unknown" not in {i.code for i in result.issues}
