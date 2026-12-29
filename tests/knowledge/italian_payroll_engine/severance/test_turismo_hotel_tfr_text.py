"""Art. 196 cc. 1-2, 2010 scan p. 162 (scan, OCR corrected).

"In ogni caso di cessazione del rapporto di lavoro il prestatore di lavoro
ha diritto ad un trattamento di fine rapporto"; "per i periodi di servizio
prestati a partire dal 1° giugno 1982 [...] calcolato in base a quanto
stabilito dalla legge 29 maggio 1982 n. 297". March 2026 level 4:
1,660.69 / 13.5 = 123.01; 0.5% * 1,661 INPS rounded base = 8.31;
accrual 123.01 - 8.31 = EUR 114.70.
"""

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_hotel_service_accrues_tfr_under_law_297() -> None:
    """The month's TFR quota is pay over 13.5 less the 0.5% IVS deduction."""
    result = run("regular", 3)
    (item,) = [i for i in result.pay_items if type(i).__name__ == "TfrAccrualItem"]

    assert item.amount == Decimal("114.70")
