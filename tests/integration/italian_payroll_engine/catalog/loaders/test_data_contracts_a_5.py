"""Bundled CCNL data files load with their expected values.

Covers Funzioni Locali Aran, Sanita Aran, Dirigenza Sanitaria Medico
Veterinaria Aran, Dirigenza Sanitaria Area Sanita Aran, Dirigenza Funzioni
Locali Aran, Dirigenza Funzioni Centrali Aran.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("dirigenza-sanitaria-area-sanita-aran")
class TestLoadDirigenzaSanitariaAreaSanitaAran:
    """Tests for CCNL Area Sanità 2022-2024 — Dirigenti Sanitari (S225)."""

    def test_dirigenza_sanitaria_area_sanita_aran_salary_tranche2(self) -> None:
        """DIRIGENTE second tranche (1/1/2024): 3846.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("3846.60")

    def test_dirigenza_sanitaria_area_sanita_aran_hourly_divisor(self) -> None:
        """Hourly divisor: 156 (Art. 59 c. 4 CCNL Area Sanità 23.01.2024)."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(156)

    def test_dirigenza_sanitaria_area_sanita_aran_specificita_allowance(
        self,
    ) -> None:
        """Specificità (124.19), and the struttura complessa allowance."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert [a.code for a in lv.fixed_allowances][:2] == [
            "SPECIFICITA_SANITARIA",
            "IND_DIREZIONE_STRUTTURA_COMPLESSA",
        ]
        sc = lv.fixed_allowances[1]
        assert sc.role == "direttore_sc"
        assert sc.monthly.value_at(date(2026, 1, 1)) == Decimal("858.23")
        assert sc.monthly.value_at(date(2023, 1, 1)) == Decimal("809.62")
        assert lv.fixed_allowances[0].monthly.value_at(date(2026, 1, 1)) == Decimal(
            "124.19"
        )


@pytest.mark.census("dirigenza-funzioni-locali-aran")
class TestLoadDirigenzaFunzioniLocaliAran:
    """Tests for CCNL Area Dirigenza Funzioni Locali 2022-2024 (S125)."""

    def test_dirigenza_funzioni_locali_aran_has_2_levels(self) -> None:
        """DIRIGENTE and the segretari of fascia C (Art. 35, 40.004,59 a year)."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        assert {lv.code for lv in ccnl.levels} == {"DIRIGENTE", "SEGRETARIO_C"}
        segretario = ccnl.level_by_code("SEGRETARIO_C")
        assert segretario.base_salary.value_at(date(2024, 1, 1)) == Decimal("3077.28")

    def test_dirigenza_funzioni_locali_aran_salary_tranche2(self) -> None:
        """DIRIGENTE second tranche (1/1/2024): 3846.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("3846.60")

    def test_dirigenza_funzioni_locali_aran_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )
