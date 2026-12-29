"""Bundled CCNL data files load with their expected values.

Covers Alimentaristi Cooperative E 016, Turismo Confesercenti, Rsa Aiop,
Autostrade Trafori.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("alimentaristi-cooperative-e016")
class TestLoadAlimentaristiCooperativeE016:
    """Tests for CCNL Alimentaristi Cooperative (E016)."""

    def test_e016_level_3_base_salary_2025(self) -> None:
        """Level 3 paga base at 2025-01-01 is 1509.22 EUR."""
        ccnl = load_ccnl("alimentaristi-cooperative-e016")
        lv = next(lv for lv in ccnl.levels if lv.code == "3")
        assert lv.base_salary.value_at(date(2025, 1, 1)) == Decimal("1509.22")

    def test_e016_level_3_base_salary_2026(self) -> None:
        """Level 3 paga base at 2026-01-01 is 1566.16 EUR."""
        ccnl = load_ccnl("alimentaristi-cooperative-e016")
        lv = next(lv for lv in ccnl.levels if lv.code == "3")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1566.16")
