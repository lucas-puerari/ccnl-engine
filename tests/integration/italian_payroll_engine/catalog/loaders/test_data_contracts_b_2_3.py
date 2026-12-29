"""Bundled CCNL data files load with their expected values.

Covers Funivie Anef, Federcasa, Fiori Recisi Ancef, Ooss Unsic Confsal.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("funivie-anef")
class TestLoadFunivieAnef:
    """Tests for CCNL Trasporto a Fune ANEF (I911)."""

    def test_funivie_anef_level4_salary_tranche1(self) -> None:
        """Level 4 paga base at first tranche 2025-05-01 = 1464.59."""
        ccnl = load_ccnl("funivie-anef")
        lv = next(lv for lv in ccnl.levels if lv.code == "4")
        assert lv.base_salary.value_at(date(2025, 6, 1)) == Decimal("1464.59")

    def test_funivie_anef_level4_salary_tranche2(self) -> None:
        """Level 4 paga base at second tranche 2025-10-01 = 1504.59."""
        ccnl = load_ccnl("funivie-anef")
        lv = next(lv for lv in ccnl.levels if lv.code == "4")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1504.59")

    def test_funivie_anef_additional_months(self) -> None:
        """14 mensilita: tredicesima natalizia + quattordicesima luglio."""
        ccnl = load_ccnl("funivie-anef")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            14
        )

    def test_funivie_anef_hourly_divisor(self) -> None:
        """Hourly divisor = 173 (Art. 18, CCNL ANEF 2025)."""
        ccnl = load_ccnl("funivie-anef")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == 173

    def test_funivie_anef_seniority_cadence(self) -> None:
        """Seniority: biennale cadence (24 months), max 5 scatti (Allegato 3)."""
        ccnl = load_ccnl("funivie-anef")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 5
