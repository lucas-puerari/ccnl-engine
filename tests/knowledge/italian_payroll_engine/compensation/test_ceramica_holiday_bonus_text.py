"""Ceramica industria art. 44, gratifica feriale (CCNL, PDF p. 58).

"Nel corso del mese di luglio sarà corrisposta ai lavoratori una gratifica
feriale nella misura del 12% del totale di minimo contrattuale e IPO."

July 2026: level C1 (2,133.51 + 123.03) x 12% = 270.78; level F 195.07.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("ceramica-industria-confindustria")
@pytest.mark.parametrize(("level", "amount"), [("C1", "270.78"), ("F", "195.07")])
def test_july_pays_twelve_percent_of_minimo_and_ipo(level: str, amount: str) -> None:
    """A hire of January 2026 with the months of the bonus year worked."""
    result = regular_period(
        ccnl_id="ceramica-industria-confindustria",
        level_code=level,
        year=2026,
        month=7,
    )

    paid = [i.amount for i in result.pay_items if "holiday_bonus" in i.item_id]
    assert paid == [Decimal(amount)]
