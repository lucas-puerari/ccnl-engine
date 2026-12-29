"""Bundled CCNL data files load with their expected values.

Covers Pulizia Artigianato Confartigianato, Aziende Termali Federterme,
Autoscuole Unasca, Agenti Immobilari Fiaip.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("aziende-termali-federterme")
class TestLoadAziendeTermaliFederterme:
    """Unit tests for CCNL Aziende Termali Federterme (K461)."""

    def test_aziende_termali_federterme_edr_on_thirteen_months(self) -> None:
        """Art. 83.II: EDR 10,32 'per 13 mensilità' on every level, not in the 14th."""
        ccnl = load_ccnl("aziende-termali-federterme")
        for lv in ccnl.levels:
            (edr,) = (a for a in lv.fixed_allowances if a.code == "EDR")
            assert edr.monthly.value_at(date(2026, 7, 1)) == Decimal("10.32")
            assert edr.months_per_year == 13

    def test_aziende_termali_federterme_hourly_divisor(self) -> None:
        """Hourly divisor is 173.33 (PDF Art. 35 + Art. 37)."""
        ccnl = load_ccnl("aziende-termali-federterme")
        assert ccnl.parameters.hourly_divisor.value_at(date(2025, 1, 1)) == Decimal(
            "173.33"
        )


@pytest.mark.census("autoscuole-unasca")
class TestLoadAutoscuoleUnasca:
    """Unit tests for CCNL Autoscuole UNASCA/CONFARCA (IC91)."""

    def test_autoscuole_unasca_hourly_divisor(self) -> None:
        """Hourly divisor is 170 (Art. 13 comma 3 CCNL)."""
        ccnl = load_ccnl("autoscuole-unasca")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(170)
