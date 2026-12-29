"""FIPE art. 114 c. 12, 2018 scan p. 95.

"I permessi non goduti entro settembre dell'anno successivo a quello di
maturazione, saranno pagati con la retribuzione in atto al momento della
predetta scadenza."  Ten hours of 2025 left in September 2026, level 4, at
1,692.69 in both files: 10 x 1,692.69 / 172 = 98.41.  The clause carries the
permits itself: the employer is not asked, and December pays nothing.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.fipe_cases import (
    CATERING,
    MAIN,
    amount,
    run,
)


def _ten_hours_left(bucket: LeaveBucket) -> PeriodState:
    """Return an opening state with ten hours of the permits of 2025.

    Returns:
        120 twelfths of an hour, none taken.
    """
    opening = PeriodState.zero()
    left = LeaveBalance(bucket, 2025, Decimal(120), Decimal(0))
    return replace(
        opening, accrual=replace(opening.accrual, leave=LeaveAccount((left,)))
    )


@pytest.mark.parametrize("ccnl", [MAIN, CATERING])
@pytest.mark.parametrize(
    "bucket",
    [LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA],
    ids=["rol", "ex-festivita"],
)
def test_the_hours_left_are_paid_in_september(ccnl: str, bucket: LeaveBucket) -> None:
    """98.41 without a choice of the employer."""
    result = run(9, ccnl=ccnl, opening=_ten_hours_left(bucket))

    item = f"leave_{bucket.value}_2026-09-regular"
    assert amount(result, item) == Decimal("98.41")
    assert "permit_carryover_unknown" not in {i.code for i in result.issues}
