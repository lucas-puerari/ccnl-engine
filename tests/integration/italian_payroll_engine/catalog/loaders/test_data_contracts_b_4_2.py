"""Bundled CCNL data files load with their expected values.

Covers Cooperative Consorzi Agricoli, Anas, Vigilanza Privata Federdat Gpg,
Vigilanza Privata Federdat Sf, Sistemazioni Idraulico Forestali Impiegati.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("cooperative-consorzi-agricoli")
class TestLoadCooperativeConsorziAgricoli:
    """Tests for CCNL Cooperative e Consorzi Agricoli (A016)."""

    def test_a016_level_1_has_ind_funzione(self) -> None:
        """Level 1 has IND_FUNZIONE_1 allowance (230.00 from Aug 2024)."""
        ccnl = load_ccnl("cooperative-consorzi-agricoli")
        lv = next(lv for lv in ccnl.levels if lv.code == "1")
        ind = next(fa for fa in lv.fixed_allowances if fa.code == "IND_FUNZIONE_1")
        assert ind.monthly.value_at(date(2024, 8, 1)) == Decimal("230.00")


@pytest.mark.census("anas")
class TestLoadAnas:
    """Unit tests for CCNL Gruppo ANAS (T511)."""

    def test_t511_hourly_divisor(self) -> None:
        """Hourly divisor is 156."""
        ccnl = load_ccnl("anas")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 9, 1)) == Decimal(156)
