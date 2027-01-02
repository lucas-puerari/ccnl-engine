"""Metalmeccanica Confimi, agreement of 28 October 2025, art. 36 (PDF p. 1).

"Minimi tabellari" of the generality of workers from 1 June 2026, categories
2 to 9.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.pay_item.facade import BaseSalaryEarning
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("metalmeccanico-confimi-pmi")
@pytest.mark.parametrize(
    ("level", "minimum"),
    [
        ("2", "1816.13"),
        ("3", "2013.98"),
        ("4", "2101.93"),
        ("5", "2251.35"),
        ("6", "2414.69"),
        ("7", "2591.17"),
        ("8", "2818.30"),
        ("9", "3133.25"),
    ],
)
def test_the_minimo_of_june_2026(level: str, minimum: str) -> None:
    """The July 2026 payslip."""
    result = regular_period(
        ccnl_id="metalmeccanico-confimi-pmi", level_code=level, month=7
    )

    (base,) = [i for i in result.pay_items if isinstance(i, BaseSalaryEarning)]
    assert base.amount == Decimal(minimum)
