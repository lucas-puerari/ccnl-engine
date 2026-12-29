"""Turismo, the unpaid absences: arts. 133 c. 5, 174, 175, 221 and 272.

2010 scan p. 126: "Il lavoratore potrà richiedere la proroga del congedo per
altri cinque giorni senza retribuzione"; p. 150, a longer unpaid leave after
the 180 days of sickness.  Level 4 hired on 1 March 2026, the month
1,660.69 (small hotels 1,653.98), a day one twenty-sixth.

- Five days: 5 / 26 x 1,660.69 = 319.36 (318.07); the month accrues 21 / 26
  of 26 days of ferie and of 104 hours of permits, 21 and 84.
- The whole month: nothing paid, nothing accrued.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)

_MARCH = date(2026, 3, 1)
_FIVE = AbsenceEvent(
    date(2026, 3, 9),
    Decimal(40),
    end_date=date(2026, 3, 13),
    working_days=5,
    suspends_accrual=True,
    no_pay_due=True,
)
_WHOLE = AbsenceEvent(
    _MARCH,
    Decimal(172),
    end_date=date(2026, 3, 31),
    working_days=26,
    suspends_accrual=True,
    no_pay_due=True,
)


@pytest.mark.parametrize(
    ("ccnl", "absence", "deducted", "accrued"),
    [
        (MAIN, _FIVE, "319.36", [21, 84]),
        (MAIN, _WHOLE, "1660.69", [0, 0]),
        (SMALL, _FIVE, "318.07", [21, 84]),
        (SMALL, _WHOLE, "1653.98", [0, 0]),
    ],
    ids=[f"{c}-{w}" for c in (MAIN, SMALL) for w in ("five-days", "whole-month")],
)
def test_an_unpaid_leave_stops_the_pay_and_the_accruals(
    ccnl: str, absence: AbsenceEvent, deducted: str, accrued: list[int]
) -> None:
    """The days come off the pay, the ferie and the permits."""
    result = run("regular", 3, ccnl=ccnl, hired=_MARCH, events=(absence,))
    assert result.closing_state is not None
    balances = result.closing_state.accrual.leave.balances

    assert amount(result, "_evt0") == Decimal(deducted)
    assert [b.accrued_twelfths for b in balances] == accrued
