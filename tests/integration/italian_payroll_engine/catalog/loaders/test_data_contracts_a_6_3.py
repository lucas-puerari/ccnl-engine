"""Bundled CCNL data files load with their expected values.

Covers Forze Polizia Ordinamento Civile, Informatica Pmi Unimatica, Scuole
Private Agidae, Assicurazioni Ania.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("informatica-pmi-unimatica")
class TestLoadInformaticaPmiUnimatica:
    """Tests for informatica-pmi-unimatica (CCNL G029 Settore Informatico)."""

    def test_informatica_pmi_unimatica_hourly_divisor(self) -> None:
        """Hourly divisor is 169 (39 h/week from 01/01/2019, Art. 113)."""
        ccnl = load_ccnl("informatica-pmi-unimatica")
        val = ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1))
        assert val == Decimal(169)
