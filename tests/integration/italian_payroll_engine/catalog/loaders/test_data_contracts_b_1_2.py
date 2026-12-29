"""Bundled CCNL data files load with their expected values.

Covers Consorzi Di Bonifica Snebi, Consorzi Agrari Assocap, Organizzazioni
Allevatori Aia, Ortofrutticoli Agrumari, Alimentari Pmi Unionalimentari.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.rules import _level_chain


@pytest.mark.census("organizzazioni-allevatori-aia")
class TestLoadOrganizzazioniAllevatoriAia:
    """Tests for CCNL Organizzazioni Allevatori A221."""

    def test_organizzazioni_allevatori_aia_hourly_divisor(self) -> None:
        """Hourly divisor 164.67 h/month (38h/week per Art. 11 CCNL)."""
        ccnl = load_ccnl("organizzazioni-allevatori-aia")
        val = ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1))
        assert val == Decimal("164.67")

    def test_organizzazioni_allevatori_aia_quadro_month(self) -> None:
        """January 2025: 2381.17 + 53.10 + 13% of 2434.27 = 2750.73.

        The 316.46 supplement also enters both extra months and the TFR base.
        """
        ccnl = load_ccnl("organizzazioni-allevatori-aia")
        level = next(lv for lv in ccnl.levels if lv.code == "1/2")
        chain = _level_chain(
            ccnl,
            level,
            1,
            frozenset(),
            date(2025, 1, 1),
            is_apprentice=False,
        )
        assert chain.base == Decimal("2381.17")
        assert chain.seniority == Decimal("53.10")
        allowance, amount = chain.allowances[0]
        assert amount == Decimal("316.46")
        assert chain.base + chain.seniority + amount == Decimal("2750.73")
        assert allowance.tfr_relevant
        assert allowance.months_per_year is None
        assert ccnl.parameters.additional_months.value_at(date(2025, 1, 1)) == 14
