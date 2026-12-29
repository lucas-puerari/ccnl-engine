"""Signed ABI art. 106 c. 3, PDF p. 252: temporary higher-level pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.compensation.test_higher_duties_stretch_text import (  # noqa: E501
    _base,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_a_substitute_receives_the_higher_table_during_the_assignment() -> None:
    """April: 7 low + 7 high + 8 low weekdays /22 = 788.92+872.56+901.62."""
    segments = (
        MonthSegment(date(2026, 4, 1), "1e2A"),
        MonthSegment(date(2026, 4, 10), "3A1"),
        MonthSegment(date(2026, 4, 21), "1e2A"),
    )
    paid = _base("bancari-abi", WorkerCategory.IMPIEGATO, "1e2A", 4, segments)
    assert paid == Decimal("2563.10")


def test_a_quadro_substitute_receives_the_assigned_qd3_rate() -> None:
    """Art. 92(3), p. 225: QD2 to QD3 for 7/22 April weekdays.

    The QD3 table is due during substitution until permanent assignment
    or the absent worker's return. QD2 is 3,965.48 and QD3 is 4,396.88;
    (4,396.88 - 3,965.48) * 7 / 22 = EUR 137.26 extra.
    """
    segments = (
        MonthSegment(date(2026, 4, 1), "QD2"),
        MonthSegment(date(2026, 4, 10), "QD3"),
        MonthSegment(date(2026, 4, 21), "QD2"),
    )
    paid = _base("bancari-abi", WorkerCategory.QUADRO, "QD2", 4, segments)
    assert paid == Decimal("4102.74")
