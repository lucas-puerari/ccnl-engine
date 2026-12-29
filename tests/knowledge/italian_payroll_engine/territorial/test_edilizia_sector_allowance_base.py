"""The indennità territoriale di settore is in the percentages of every province.

CCNL edilizia industria, coordinated text of 2025, art. 24 point 3 (PDF p. 31)
lists the "indennità territoriale di settore" among the elements of the 4.95%
(art. 5-bis) and the 18.5% (art. 18) of every operaio, whatever the province.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.territorial.loaders import load_territorial_tables
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")


def test_the_allowance_of_firenze_is_in_the_percentages() -> None:
    """October 2026: (8.40 + 3.00 + 1.46) x 176 = 2,263.36 at 4.95% and 18.5%."""
    result = building_payslip(
        "edilizia-ance 3 operaio", month=10, hours=176, province="IT-FI"
    )
    paid = {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}
    assert paid["riposi_annui"] == Decimal("112.04")
    assert paid["cassa_edile"] == Decimal("418.72")


def test_every_table_counts_the_allowance() -> None:
    """No province may leave it out."""
    left_out = [
        table.provinces
        for table in load_territorial_tables("edilizia-industria")
        for element in table.elements
        if element.code == "its" and not element.percentage_base
    ]
    assert left_out == []
