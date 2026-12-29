"""Edilizia ANCE: the pay tables of March 2026 of seven provinces.

Each province prints its own amounts by the hour: level 2 of the operai,
176 hours, and the premio di produzione of level 3 of the impiegati.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance", "edilizia-ance-impiegati")


@pytest.mark.parametrize(
    ("province", "its"),
    [
        # 1.416, 1.35, 1.15, 1.27, 1.27, 1.30, 1.24 and 1.27 x 176
        ("IT-AO", "249.22"),
        ("IT-TN", "237.60"),
        ("IT-TE", "202.40"),
        ("IT-CB", "223.52"),
        ("IT-IS", "223.52"),
        ("IT-MT", "228.80"),
        ("IT-PZ", "218.24"),
        ("IT-CS", "223.52"),
    ],
)
def test_the_indennita_territoriale_of_the_operai(province: str, its: str) -> None:
    """The amount of an hour of level 2, for the hours worked."""
    result = building_payslip("edilizia-ance 2 operaio", hours=176, province=province)
    (paid,) = (
        i.amount for i in result.pay_items if i.item_id.startswith("allowance_its_")
    )
    assert paid == Decimal(its)


@pytest.mark.parametrize(
    ("province", "premium"),
    [
        ("IT-AO", "260.35"),
        ("IT-TE", "215.71"),
        ("IT-CB", "237.23"),
        ("IT-MT", "232.02"),
        ("IT-PZ", "238.01"),
        ("IT-CS", "234.72"),
    ],
)
def test_the_premio_di_produzione_of_the_impiegati(province: str, premium: str) -> None:
    """The month of level 3."""
    result = building_payslip(
        "edilizia-ance-impiegati 3 impiegato",
        province=province,
        run=PayrollRun.regular(2026, 3),
    )
    (paid,) = (
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("allowance_premio_produzione_")
    )
    assert paid == Decimal(premium)
