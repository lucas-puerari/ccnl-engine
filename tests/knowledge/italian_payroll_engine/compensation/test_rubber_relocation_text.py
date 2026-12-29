"""Signed base Art. 31 c. 5, PDF p. 60, and Art. 19 c. 1, p. 45.

A level I worker at the new location in January 2026 has minimum pay
EUR 1,614.73. Ordered transfer of stable residence: alone one half,
EUR 807.37 rounded to cents; with family one full month, EUR 1,614.73.
Expenses actually incurred and the Art. 30 travel day are separate.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("family", "amount"), [(0, "807.37"), (1, "1614.73")], ids=["alone", "with-family"]
)
def test_ordered_move_pays_half_or_one_month(family: int, amount: str) -> None:
    """The number of family members does not multiply the one-month award."""
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        events=(
            TravelAllowanceEvent(
                date(2026, 1, 8), 1, True, "none", relocation=True, dependants=family
            ),
        ),
    )
    amounts = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert amounts == [Decimal(amount)]
