"""The permits left in the hours account of Federmeccanica, paid at its end.

CCNL 22 November 2025, definitive text, Sez. IV Tit. III art. 5 (p. 116): the
permits not taken in their year go 'in un apposito Conto ore individuale per
un ulteriore periodo di 24 mesi'; then the hours left 'saranno liquidate con
la retribuzione in atto al momento della scadenza'.  Those of 2024 end with
December 2026.  C3 with one scatto: 2,241.07 / 173 = 12.954162 an hour.  Of
the 104 hours of 2024, 94 were taken: 10 x 12.954162 = 129.54.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")


def _left(year: int) -> LeaveBalance:
    # In twelfths of an hour: 104 accrued, 94 taken.
    return LeaveBalance(LeaveBucket.ROL, year, Decimal(1248), Decimal(1128))


@pytest.mark.parametrize(
    ("month", "year", "amount"),
    [
        pytest.param(12, 2024, "129.54", id="2024-in-december"),
        pytest.param(11, 2024, "0", id="2024-in-november"),
        pytest.param(12, 2025, "0", id="2025-in-december"),
    ],
)
def test_the_hours_left_are_paid_after_two_years(
    month: int, year: int, amount: str
) -> None:
    """Ten hours, at the pay of December 2026 and not before."""
    result = run(month, leave=(_left(year),))
    assert paid(result, f"leave_rol_2026-{month}-regular") == Decimal(amount)
