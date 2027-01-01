"""TFR settlement at the termination and its separate tax, through the run.

Art. 19 c. 1 TUIR (Normattiva, text in force from 12-8-2006 to 31-12-2026):
the TFR "costituisce reddito per un importo che si determina riducendo il
suo ammontare delle rivalutazioni già assoggettate ad imposta sostitutiva";
the rate is the one "determinata con riferimento all'anno in cui è maturato
il diritto alla percezione, corrispondente all'importo che risulta dividendo
il suo ammontare [...] al netto delle rivalutazioni già assoggettate ad
imposta sostitutiva, per il numero degli anni e frazione di anno preso a
base di commisurazione, e moltiplicando il risultato per dodici".  Art. 11
TUIR as amended by L. 199/2025 art. 1 c. 3: 23% up to EUR 28,000, 33% up to
EUR 50,000, 43% above.  Art. 2120 c. 1 c.c.: a fraction of month of at
least 15 days is a whole month.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    TfrFundBalance,
)

_ADVANCED = TfrFundBalance(
    2025,
    Decimal("20000.00"),
    Decimal("500.00"),
    Decimal("8000.00"),
    advances_taxable=Decimal("7800.00"),
    advances_tax=Decimal("1900.00"),
)


def test_the_taxable_of_the_advances_cannot_exceed_them() -> None:
    """The taxable is the advances less their revaluations."""
    with pytest.raises(InvalidInputError, match="advances_taxable"):
        replace(_ADVANCED, advances_taxable=Decimal("8000.01"))
