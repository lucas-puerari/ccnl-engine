"""Turismo art. 111 c. 7, 2010 scan p. 115.

"I permessi non goduti entro l'anno di maturazione saranno pagati con la
retribuzione in atto al momento della scadenza oppure potranno essere
fruiti, con le medesime modalità sopra previste, entro e non oltre il 30
giugno dell'anno seguente."  Ten hours of 2025 carried into 2026 and not
taken by June, level 4: 10 x 1,695.69 / 172 = 98.59 (small hotels
10 x 1,688.98 / 172 = 98.20).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)


def _ten_hours_left() -> PeriodState:
    """Return an opening state with ten hours of the permits of 2025.

    Returns:
        120 twelfths of an hour, none taken.
    """
    opening = PeriodState.zero()
    left = LeaveBalance(LeaveBucket.ROL, 2025, Decimal(120), Decimal(0))
    leave = LeaveAccount((left,))
    return replace(opening, accrual=replace(opening.accrual, leave=leave))


@pytest.mark.parametrize(
    ("ccnl", "due"), [(MAIN, "98.59"), (SMALL, "98.20")], ids=[MAIN, SMALL]
)
def test_the_hours_left_are_paid_in_june(ccnl: str, due: str) -> None:
    """The employer that carries the permits pays what is left on 30 June."""
    result = run(
        "regular",
        6,
        ccnl=ccnl,
        employer={"permit_carryover": True},
        opening=_ten_hours_left(),
    )

    assert amount(result, "leave_rol_2026-06-regular") == Decimal(due)


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
def test_an_unstated_carryover_is_asked_for(ccnl: str) -> None:
    """Paid at the year end or carried to June: the employer says which."""
    result = run("regular", 6, ccnl=ccnl, opening=_ten_hours_left())

    assert "permit_carryover_unknown" in {i.code for i in result.issues}
