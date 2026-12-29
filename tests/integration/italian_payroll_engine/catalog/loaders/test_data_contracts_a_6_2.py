"""Bundled CCNL data files load with their expected values.

Covers Trasporto Aereo Assaeroporti, Igiene Ambientale Utilitalia, Impiegati
Tecnici Agricoli.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("igiene-ambientale-utilitalia")
class TestLoadIgieneAmbientaleUtilitalia:
    """Tests for CCNL Igiene Ambientale — Servizi Ambientali (K540)."""

    def test_igiene_ambientale_utilitalia_hourly_divisor(self) -> None:
        """Hourly divisor is 169 (Art. 28)."""
        ccnl = load_ccnl("igiene-ambientale-utilitalia")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 6, 1)) == Decimal(169)
