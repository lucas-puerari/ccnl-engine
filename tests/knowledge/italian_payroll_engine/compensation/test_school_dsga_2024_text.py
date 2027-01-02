"""The signed 2024 fixed director allowance."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.compensation.test_istruzione_school_fixed_allowances_text import (
    historical_allowance,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_2024_dsga_increase() -> None:
    """2022-24 A4 p. 52: (2,764.20 + 110.50) / 12 rounds to 239.56."""
    for day, expected in (
        (date(2023, 12, 31), "230.35"),
        (date(2024, 1, 1), "239.56"),
        (date(2024, 12, 31), "239.56"),
        (date(2025, 1, 1), "252.66"),
    ):
        got = historical_allowance("FUNZIONARIO_ED_ESPERTO", "DSGA_FIXED", day)
        assert got is not None
        assert got.quantize(Decimal("0.01")) == Decimal(expected)
