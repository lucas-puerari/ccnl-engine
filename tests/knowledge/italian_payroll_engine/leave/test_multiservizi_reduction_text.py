"""Multiservizi art. 42 (2011 text, p. 61): the 40 hours in a part month, by hand.

"L'orario di lavoro è ridotto di 40 ore annue": no rule for a month worked in
part.  Our reading is the one the same article has for the ferie: "le frazioni
di mese non superiori ai 15 giorni non saranno calcolate, mentre saranno
considerate come mese intero se superiori ai 15 giorni".

A month is 40 / 12 hours, each a 173rd of the pay of level 2: ANIP 1,303.50,
25.12; cooperative 1,343.50, 25.89.  Two months are 50.23 and 51.77.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    OPERAIO,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.balance.models import PeriodState

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]


def _run(
    ccnl: str,
    number: int,
    opening: PeriodState,
    *,
    hired: date = date(2025, 1, 1),
    ended: date | None = None,
) -> PeriodResult:
    return run(
        "regular",
        number,
        ccnl=ccnl,
        hired=hired,
        ended=ended,
        employment={
            "level_code": "2",
            "category": OPERAIO,
            "roles": frozenset(),
            "full_time_week_days": 5,
        },
        opening=opening,
    )


def _hours_paid(result: PeriodResult) -> Decimal:
    """Return what the end pays for the hours of reduction left.

    Returns:
        The amount, zero without a payment.
    """
    codes = {b.detail for b in result.blockers}
    assert "residual_leave_estimated" not in codes
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("leave_rol")),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("ccnl", "last", "paid"),
    [
        (ANIP, 13, "0"),
        (ANIP, 20, "25.12"),
        (COOP, 13, "0"),
        (COOP, 20, "25.89"),
    ],
    ids=["anip-13", "anip-20", "cooperative-13", "cooperative-20"],
)
def test_the_month_of_the_end(ccnl: str, last: int, paid: str) -> None:
    """Nothing carried in: twenty days are a whole month, thirteen are none."""
    opening = fresh_tax_year(2026, leave_balances=())
    march = _run(ccnl, 3, opening, ended=date(2026, 3, last))

    assert _hours_paid(march) == Decimal(paid)


@pytest.mark.parametrize(
    ("ccnl", "first", "paid"),
    [
        (ANIP, 16, "50.23"),
        (ANIP, 17, "25.12"),
        (COOP, 16, "51.77"),
        (COOP, 17, "25.89"),
    ],
    ids=["anip-16", "anip-17", "cooperative-16", "cooperative-17"],
)
def test_the_month_of_the_hire_at_the_end(ccnl: str, first: int, paid: str) -> None:
    """Hired in March, out on 30 April: sixteen days count, fifteen do not."""
    hired = date(2026, 3, first)
    opening = fresh_tax_year(2026, leave_balances=())
    march = _run(ccnl, 3, opening, hired=hired)
    april = _run(ccnl, 4, march.closing_state, hired=hired, ended=date(2026, 4, 30))

    assert _hours_paid(april) == Decimal(paid)
