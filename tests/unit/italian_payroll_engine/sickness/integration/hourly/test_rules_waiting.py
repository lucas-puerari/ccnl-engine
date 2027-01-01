"""The waiting days of the hourly treatment go by the length of the illness."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.types import present


@pytest.mark.parametrize(
    ("length", "coefficient"),
    [(6, "0"), (7, "0.5495"), (12, "0.5495"), (13, "1.0495")],
)
def test_the_longest_tier_passed_pays_the_waiting_days(
    length: int, coefficient: str
) -> None:
    """Edilizia ANCE art. 26: more than 6 days, then more than 12."""
    work = present(load_ccnl("edilizia-ance").work_rules)
    hourly = present(present(work.sickness_rules).hourly_employer_integration)

    assert hourly.coefficient(1, length, Decimal("0.5")) == Decimal(coefficient)
