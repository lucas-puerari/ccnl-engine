"""Bundled CCNL data files load with their expected values.

Covers Cemento Calce Gesso Industria, Lapidei Industria, Marittimi Industria
Armatoriale, Industria Turistica Federturismo.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("cemento-calce-gesso-industria")
class TestLoadCementoCalceGessoIndustria:
    """Tests for F032 CCNL Cemento, Calce e Gesso — Industria (Federbeton)."""

    def test_cemento_hourly_divisor(self) -> None:
        """Hourly divisor = 175."""
        ccnl = load_ccnl("cemento-calce-gesso-industria")
        assert ccnl.parameters.hourly_divisor.value_at(date(2025, 10, 1)) == Decimal(
            175
        )

    def test_cemento_seniority_cadence(self) -> None:
        """Seniority: 24-month cadence, max 5 scatti biennali (Art. 48)."""
        ccnl = load_ccnl("cemento-calce-gesso-industria")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 5


@pytest.mark.census("lapidei-industria")
class TestLoadLapideiIndustria:
    """Tests for CCNL Lapidei — Industria (F041)."""

    def test_lapidei_edr_uniform(self) -> None:
        """EDR is 10.33 EUR/month across all levels."""
        ccnl = load_ccnl("lapidei-industria")
        for lv in ccnl.levels:
            edr = next(fa for fa in lv.fixed_allowances if fa.code == "EDR")
            assert edr.monthly.value_at(date(2026, 7, 1)) == Decimal("10.33")

    def test_lapidei_seniority_cadence(self) -> None:
        """Seniority: 24-month cadence, max 5 scatti biennali."""
        ccnl = load_ccnl("lapidei-industria")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 5
