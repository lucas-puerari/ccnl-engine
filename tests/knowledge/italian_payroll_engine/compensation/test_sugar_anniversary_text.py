"""Industria alimentare, sugar norms, punto 25: the award of the 25th year.

"Ricorrendo per qualsiasi lavoratore - operaio o impiegato - 25 anni di
servizio prestato" an award of at least one month of normal pay for the
impiegati and 200 hours for the operai; punto 14: the hour is the monthly pay
over 174, and the normal pay is the minimo, the steps and the contingenza, with
the fixed production premium of punto 17 and without the EDR and the IAR.

Level 6 hired on 15 April 2001, with five biennial steps of 22.35: 1,204.74 +
111.75 + 515.31 + 30.81 = 1,862.61; 200 x 1,862.61 / 174 = 2,140.93.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("alimentari-federalimentare")


@pytest.mark.parametrize(
    ("category", "amount"),
    [(WorkerCategory.IMPIEGATO, "1862.61"), (WorkerCategory.OPERAIO, "2140.93")],
    ids=["impiegato", "operaio"],
)
def test_the_award_in_the_month_of_the_anniversary(
    category: WorkerCategory, amount: str
) -> None:
    """Paid in April 2026, the 25th year of service."""
    result = run(
        "regular",
        4,
        ccnl="alimentari-federalimentare",
        hired=date(2001, 4, 15),
        employment={"level_code": "6", "category": category},
        employer={"subsector": "saccarifero"},
    )
    assert [i.amount for i in result.pay_items if i.kind == "bonus_earning"] == [
        Decimal(amount)
    ]
