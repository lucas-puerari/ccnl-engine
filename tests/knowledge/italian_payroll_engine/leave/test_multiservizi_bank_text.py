"""Multiservizi art. 31 (2021 text, p. 48): the bank of the hours, by hand.

Of the hours past the 45th of a week a worker banks, the "relative maggiorazioni"
are paid and the hours rested "entro 6 mesi successivi a quello di effettuazione
della prestazione"; those that cannot be are paid "entro 12 mesi [...] sulla base
della retribuzione oraria in vigore a quella data".  Our reading: the hours left
of a year are paid with the pay of June of the next one.

Level 2: ANIP 1,303.50 / 173 x 4 = 30.14.  The cooperative file has a rise in May
2026: four hours of 2025 are 1,378.50 / 173 x 4 = 31.87 in June, 1,343.50 and 31.06
for who leaves in April.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import LeaveBucket, OvertimeEvent
from italian_payroll_engine.inputs import LeaveBalance
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    OPERAIO,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_HIRED = date(2025, 1, 1)
_LEFT = LeaveBalance(LeaveBucket.BANCA_ORE, 2025, Decimal(48), Decimal(0))


def _run(
    ccnl: str,
    number: int,
    *events: WorkEvent,
    left: bool = True,
    ended: date | None = None,
) -> PeriodResult:
    return run(
        "regular",
        number,
        ccnl=ccnl,
        hired=_HIRED,
        ended=ended,
        events=events,
        employment={
            "level_code": "2",
            "category": OPERAIO,
            "roles": frozenset(),
            "full_time_week_days": 5,
        },
        opening=fresh_tax_year(2026, leave_balances=(_LEFT,) if left else ()),
    )


def _paid(result: PeriodResult) -> Decimal:
    """Return what the run pays of the bank.

    Returns:
        The amount, zero without a payment.
    """
    return sum(
        (i.amount for i in result.pay_items if "banca_ore" in i.item_id), Decimal(0)
    )


@pytest.mark.parametrize(
    ("ccnl", "june", "april"),
    [(ANIP, "30.14", "30.14"), (COOP, "31.87", "31.06")],
    ids=["anip", "cooperative"],
)
def test_the_hours_left_are_paid_in_june(ccnl: str, june: str, april: str) -> None:
    """Nothing before June; all of them at the end of the employment."""
    assert _paid(_run(ccnl, 5)) == Decimal(0)
    assert _paid(_run(ccnl, 6)) == Decimal(june)
    assert _paid(_run(ccnl, 4, ended=date(2026, 4, 30))) == Decimal(april)


@pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])
def test_the_hours_of_the_year_stay_in_the_bank(ccnl: str) -> None:
    """Four hours of March 2026 are in the account of the year, not paid."""
    hours = OvertimeEvent(date(2026, 3, 14), Decimal(4), banked=True)
    march = _run(ccnl, 3, hours, left=False)
    (bank,) = (
        b
        for b in march.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.BANCA_ORE
    )

    assert (bank.year, bank.residual) == (2026, Decimal(4))
    assert _paid(march) == Decimal(0)
