"""2014 signed CCNL art. 29 p. 32: one third of overtime is recovered.

The employer reports the eight unpaid rest hours in the following semester;
wood level D loses EUR 75.39 at the 174-hour divisor.
"""

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.absence.test_wood_stone_unpaid_text import (
    _run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_overtime_recovery_eight_unpaid_hours() -> None:
    """Art. 29: 24 accumulated overtime hours yield eight unpaid rest hours."""
    assert _run("8", None).unpaid_absence_deduction == Decimal("75.39")
