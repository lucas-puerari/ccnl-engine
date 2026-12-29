"""Bundled CCNL data files load with their expected values.

Covers Edilizia Pmi Confapi Aniem, Edilizia Cooperative Ancpl, Metalmeccanico
Confimi Pmi, Noleggio Autobus Conducente Anav, Materiali Costruzione Lapidei
Confapi.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("metalmeccanico-confimi-pmi")
class TestLoadMetalmeccanicoConfimiPmi:
    """Tests for CCNL Metalmeccanici Piccola Industria CONFIMI (C01A)."""

    def test_metalmeccanico_confimi_pmi_level5_salary_t1(self) -> None:
        """Level 5 base salary is 2251.35 EUR at T1 tranche (01/06/2026)."""
        ccnl = load_ccnl("metalmeccanico-confimi-pmi")
        lv5 = next(lv for lv in ccnl.levels if lv.code == "5")
        period = next(
            p
            for p in lv5.base_salary.periods
            if p.valid_from.isoformat() == "2026-06-01"
        )
        assert period.value == Decimal("2251.35")

    def test_metalmeccanico_confimi_pmi_hourly_divisor(self) -> None:
        """Hourly divisor is 173."""
        ccnl = load_ccnl("metalmeccanico-confimi-pmi")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 6, 1)) == Decimal(173)
