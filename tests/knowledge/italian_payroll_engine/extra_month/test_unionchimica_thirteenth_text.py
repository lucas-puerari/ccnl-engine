"""Chimica affini PMI, art. 33 (text of 2009, PDF p. 186): the tredicesima.

"tanti dodicesimi dell'ammontare della tredicesima mensilità quanti sono i mesi di
servizio prestati presso l'azienda, computando come mese intero la frazione di mese
superiore a 15 giorni".  Level D, 2,267.00:

- hired on 15 September 2026, 16 days: four twelfths, 755.67;
- hired on 16 September, 15 days: three, 566.75.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("hired", "amount"), [(15, "755.67"), (16, "566.75")], ids=["16-days", "15-days"]
)
def test_a_month_of_more_than_fifteen_days(hired: int, amount: str) -> None:
    """The month of the hire counts with the sixteenth day."""
    december = run(
        12,
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        hired=date(2026, 9, hired),
        thirteenth=True,
    )

    assert december.period_gross == Decimal(amount)
