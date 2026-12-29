"""Art. 160 c. 1, 2010 scan p. 141 (scan, OCR corrected).

"in occasione delle ricorrenze natalizie a tutto il personale verrà
corrisposta una gratifica pari ad una mensilità di retribuzione in atto".
Level 4 in December 2026: one current monthly wage = EUR 1,695.69.
"""

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_christmas_thirteenth_pays_one_current_month() -> None:
    """The Christmas thirteenth is the current monthly wage."""
    result = run("thirteenth", 12)

    assert result.period_gross == Decimal("1695.69")
