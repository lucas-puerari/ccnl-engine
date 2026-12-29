"""Art. 161 c. 4, as replaced by the agreement of 5 July 2024, p. 46.

Signed scan sha256
a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, read by
OCR: "i giorni lavorati — determinati in ventiseiesimi — relativi alle
frazioni di mese non interamente lavorato, daranno diritto alla maturazione
di un ugual numero di ventiseiesimi di un rateo mensile."  Hired 16 June
2026, level 4: 15 calendar days less the Sundays 21 and 28 June are 13
worked days; 1,695.69 / 12 * 13 / 26 = EUR 70.65.
"""

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_partial_june_fourteenth_accrues_worked_twenty_sixths() -> None:
    """Thirteen worked days earn thirteen twenty-sixths of one twelfth."""
    result = run("fourteenth", 6, hired=date(2026, 6, 16))

    assert result.period_gross == Decimal("70.65")
