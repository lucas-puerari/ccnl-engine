"""Art. 160 c. 2, 2024 signed agreement p. 45 (scan, OCR corrected).

"i giorni lavorati - determinati in ventiseiesimi - relativi alle frazioni
di mese non interamente lavorato, daranno diritto alla maturazione di un
ugual numero di ventiseiesimi di un rateo mensile."
Hired 16 December 2026: 14 working days excluding two Sundays, so
1,695.69 / 12 * 14 / 26 = EUR 76.09, rounded to cents.
"""

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_partial_december_thirteenth_accrues_worked_twenty_sixths() -> None:
    """Fourteen working days earn fourteen twenty-sixths of one twelfth."""
    result = run("thirteenth", 12, hired=date(2026, 12, 16))

    assert result.period_gross == Decimal("76.09")
