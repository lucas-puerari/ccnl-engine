"""The signed 2024 fixed director allowance."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_2024_dsga_increase() -> None:
    """2022-24 A4 p. 52: (2,764.20 + 110.50) / 12 rounds to 239.56."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    allowance = next(
        item
        for item in ccnl.level_by_code("FUNZIONARIO_ED_ESPERTO").fixed_allowances
        if item.code == "DSGA_FIXED"
    )
    for day, expected in (
        (date(2023, 12, 31), "230.35"),
        (date(2024, 1, 1), "239.56"),
        (date(2024, 12, 31), "239.56"),
        (date(2025, 1, 1), "252.66"),
    ):
        got = allowance.monthly.value_at(day)
        assert got.quantize(Decimal("0.01")) == Decimal(expected)
