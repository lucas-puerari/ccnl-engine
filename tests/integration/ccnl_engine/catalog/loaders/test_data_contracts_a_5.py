"""Bundled CCNL data files load with their expected values.

Covers Funzioni Locali Aran, Sanita Aran, Dirigenza Sanitaria Medico
Veterinaria Aran, Dirigenza Sanitaria Area Sanita Aran, Dirigenza Funzioni
Locali Aran, Dirigenza Funzioni Centrali Aran.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.catalog.loaders import load_ccnl


class TestLoadFunzioniLocaliAran:
    """Tests for CCNL Comparto Funzioni Locali 2022-2024 (ARAN)."""

    def test_funzioni_locali_aran_loads(self) -> None:
        """Contract loads with correct id and CNEL code S105."""
        ccnl = load_ccnl("funzioni-locali-aran")
        assert ccnl.meta.ccnl_id == "funzioni-locali-aran"
        assert ccnl.meta.cnel_code == "S105"

    def test_funzioni_locali_aran_has_4_levels(self) -> None:
        """Contract has exactly 4 areas (Operatori, Oper.Esp., Istruttori, Funz.EQ)."""
        ccnl = load_ccnl("funzioni-locali-aran")
        assert len(ccnl.levels) == 4
        codes = {lv.code for lv in ccnl.levels}
        assert codes == {
            "OPERATORI",
            "OPERATORI_ESPERTI",
            "ISTRUTTORI",
            "FUNZIONARI_EQ",
        }

    def test_funzioni_locali_aran_istruttori_salary_tranche1(self) -> None:
        """ISTRUTTORI from 1/4/2023 (new classification): 1782.74 EUR/month."""
        ccnl = load_ccnl("funzioni-locali-aran")
        lv = ccnl.level_by_code("ISTRUTTORI")
        assert lv.base_salary.value_at(date(2023, 4, 1)) == Decimal("1782.74")

    def test_funzioni_locali_aran_istruttori_salary_tranche2(self) -> None:
        """ISTRUTTORI second tranche (1/1/2024): 1915.55 EUR/month."""
        ccnl = load_ccnl("funzioni-locali-aran")
        lv = ccnl.level_by_code("ISTRUTTORI")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("1915.55")

    def test_funzioni_locali_aran_level_ordering(self) -> None:
        """FUNZIONARI_EQ is highest-order; OPERATORI is lowest-order."""
        ccnl = load_ccnl("funzioni-locali-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["FUNZIONARI_EQ"] == max(orders.values())
        assert orders["OPERATORI"] == min(orders.values())

    def test_funzioni_locali_aran_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("funzioni-locali-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_funzioni_locali_aran_hourly_divisor(self) -> None:
        """Hourly divisor: 156 (Art. 74 CCNL 16.11.2022, 36h/week)."""
        ccnl = load_ccnl("funzioni-locali-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(156)

    def test_funzioni_locali_aran_indennita_di_comparto(self) -> None:
        """Every area carries the indennità di comparto of Tabella C, 12 months."""
        ccnl = load_ccnl("funzioni-locali-aran")
        for lv in ccnl.levels:
            (allowance,) = lv.fixed_allowances
            assert allowance.code == "INDENNITA_COMPARTO"
            assert allowance.months_per_year == 12
        istruttori = ccnl.level_by_code("ISTRUTTORI").fixed_allowances[0]
        assert istruttori.monthly.value_at(date(2025, 12, 31)) == Decimal("45.80")
        assert istruttori.monthly.value_at(date(2026, 1, 1)) == Decimal("32.06")

    def test_funzioni_locali_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("funzioni-locali-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_funzioni_locali_aran_seniority_cadence(self) -> None:
        """Seniority: maximum_count=0 (differenziali non automatici, Art. 14)."""
        ccnl = load_ccnl("funzioni-locali-aran")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 1
        assert si.maximum_count == 0


class TestLoadSanitaAran:
    """Tests for CCNL Comparto Sanità 2022-2024 (sanita-aran, CNEL S205)."""

    def test_sanita_aran_loads(self) -> None:
        """File loads successfully and has correct id and CNEL code."""
        ccnl = load_ccnl("sanita-aran")
        assert ccnl.meta.ccnl_id == "sanita-aran"
        assert ccnl.meta.cnel_code == "S205"

    def test_sanita_aran_has_5_levels(self) -> None:
        """Contract has exactly 5 areas."""
        ccnl = load_ccnl("sanita-aran")
        assert len(ccnl.levels) == 5
        codes = {lv.code for lv in ccnl.levels}
        assert codes == {
            "SUPPORTO",
            "OPERATORI",
            "ASSISTENTI",
            "PROFESSIONISTI",
            "ELEVATA_QUALIFICAZIONE",
        }

    def test_sanita_aran_professionisti_salary_tranche1(self) -> None:
        """PROFESSIONISTI from 1/1/2023 (new classification): 1941.58 EUR/month."""
        ccnl = load_ccnl("sanita-aran")
        lv = ccnl.level_by_code("PROFESSIONISTI")
        assert lv.base_salary.value_at(date(2023, 1, 1)) == Decimal("1941.58")

    def test_sanita_aran_professionisti_salary_tranche2(self) -> None:
        """PROFESSIONISTI second tranche (1/1/2024): 2076.58 EUR/month."""
        ccnl = load_ccnl("sanita-aran")
        lv = ccnl.level_by_code("PROFESSIONISTI")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("2076.58")

    def test_sanita_aran_level_ordering(self) -> None:
        """ELEVATA_QUALIFICAZIONE is highest-order; SUPPORTO is lowest-order."""
        ccnl = load_ccnl("sanita-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["ELEVATA_QUALIFICAZIONE"] == max(orders.values())
        assert orders["SUPPORTO"] == min(orders.values())

    def test_sanita_aran_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only, Art. 57)."""
        ccnl = load_ccnl("sanita-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_sanita_aran_hourly_divisor(self) -> None:
        """Hourly divisor: 156 (Art. 26 CCNL, 36h/week)."""
        ccnl = load_ccnl("sanita-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(156)

    @pytest.mark.parametrize(
        ("level", "on", "amount"),
        [
            ("PROFESSIONISTI", date(2023, 6, 1), "72.79"),
            ("PROFESSIONISTI", date(2024, 6, 1), "80.73"),
            ("PROFESSIONISTI", date(2025, 6, 1), "87.79"),
            ("ASSISTENTI", date(2025, 6, 1), "78.27"),
            ("OPERATORI", date(2025, 6, 1), "73.41"),
        ],
    )
    def test_sanita_aran_nursing_allowance(
        self, level: str, on: date, amount: str
    ) -> None:
        """Art. 65 Tabella 3 p. 108: 12 months, role infermiere."""
        ccnl = load_ccnl("sanita-aran")
        allowance = next(
            a
            for a in ccnl.level_by_code(level).fixed_allowances
            if a.code == "IND_SPECIFICITA_INFERMIERISTICA"
        )
        assert allowance.monthly.value_at(on) == Decimal(amount)
        assert (allowance.role, allowance.months_per_year) == ("infermiere", 12)

    def test_sanita_aran_no_nursing_allowance(self) -> None:
        """No nursing profile in the support area."""
        level = load_ccnl("sanita-aran").level_by_code("SUPPORTO")
        codes = {a.code for a in level.fixed_allowances}
        assert "IND_SPECIFICITA_INFERMIERISTICA" not in codes

    def test_sanita_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("sanita-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_sanita_aran_seniority_cadence(self) -> None:
        """Seniority: maximum_count=0 (DEP non automatici, Art. 60)."""
        ccnl = load_ccnl("sanita-aran")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 1
        assert si.maximum_count == 0


class TestLoadDirigenzaSanitariaMedicoVeterinariaAran:
    """Tests for CCNL Area Sanità 2022-2024 — Dirigenti Medici e Vet (S225)."""

    def test_dirigenza_sanitaria_medico_veterinaria_aran_loads(self) -> None:
        """File loads and has correct id and CNEL code."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        assert ccnl.meta.ccnl_id == "dirigenza-sanitaria-medico-veterinaria-aran"
        assert ccnl.meta.cnel_code == "S225"

    def test_dirigenza_sanitaria_medico_veterinaria_aran_has_1_level(
        self,
    ) -> None:
        """Contract has exactly 1 level (DIRIGENTE)."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        assert len(ccnl.levels) == 1
        assert {lv.code for lv in ccnl.levels} == {"DIRIGENTE"}

    def test_dirigenza_sanitaria_medico_veterinaria_aran_salary_tranche1(
        self,
    ) -> None:
        """DIRIGENTE first tranche (2019-12-19): 3616.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert lv.base_salary.value_at(date(2019, 12, 19)) == Decimal("3616.60")

    def test_dirigenza_sanitaria_medico_veterinaria_aran_salary_tranche2(
        self,
    ) -> None:
        """DIRIGENTE second tranche (1/1/2024): 3846.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("3846.60")

    def test_dirigenza_sanitaria_medico_veterinaria_aran_level_ordering(
        self,
    ) -> None:
        """DIRIGENTE is both highest-order and lowest-order (single level)."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["DIRIGENTE"] == max(orders.values())
        assert orders["DIRIGENTE"] == min(orders.values())

    def test_dirigenza_sanitaria_medico_veterinaria_aran_additional_months(
        self,
    ) -> None:
        """Additional months: 13 (Art. 11 — 'per 13 mensilità')."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_dirigenza_sanitaria_medico_veterinaria_aran_hourly_divisor(
        self,
    ) -> None:
        """Hourly divisor: 156 (Art. 59 c. 4 CCNL Area Sanità 23.01.2024)."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(156)

    def test_dirigenza_sanitaria_medico_veterinaria_aran_specificita_allowance(
        self,
    ) -> None:
        """Specificità, and the struttura complessa allowance of art. 16."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert [a.code for a in lv.fixed_allowances][:3] == [
            "SPECIFICITA_MEDICO_VETERINARIA",
            "IND_DIREZIONE_STRUTTURA_COMPLESSA",
            "ANTICIPAZIONE_2022_2023",
        ]
        sc = lv.fixed_allowances[1]
        assert sc.role == "direttore_sc"
        assert sc.monthly.value_at(date(2026, 1, 1)) == Decimal("858.23")
        assert sc.monthly.value_at(date(2023, 1, 1)) == Decimal("809.62")
        assert lv.fixed_allowances[0].monthly.value_at(date(2026, 1, 1)) == Decimal(
            "728.15"
        )
        assert lv.fixed_allowances[0].monthly.value_at(date(2021, 1, 1)) == Decimal(
            "652.03"
        )

    def test_dirigenza_sanitaria_medico_veterinaria_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_dirigenza_sanitaria_medico_veterinaria_aran_seniority_cadence(
        self,
    ) -> None:
        """Seniority: maximum_count=0 (no automatic scatti per dirigenza)."""
        ccnl = load_ccnl("dirigenza-sanitaria-medico-veterinaria-aran")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 1
        assert si.maximum_count == 0


@pytest.mark.census("dirigenza-sanitaria-area-sanita-aran")
class TestLoadDirigenzaSanitariaAreaSanitaAran:
    """Tests for CCNL Area Sanità 2022-2024 — Dirigenti Sanitari (S225)."""

    def test_dirigenza_sanitaria_area_sanita_aran_loads(self) -> None:
        """File loads and has correct id and CNEL code."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        assert ccnl.meta.ccnl_id == "dirigenza-sanitaria-area-sanita-aran"
        assert ccnl.meta.cnel_code == "S225"

    def test_dirigenza_sanitaria_area_sanita_aran_has_1_level(self) -> None:
        """Contract has exactly 1 level (DIRIGENTE)."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        assert len(ccnl.levels) == 1
        assert {lv.code for lv in ccnl.levels} == {"DIRIGENTE"}

    def test_dirigenza_sanitaria_area_sanita_aran_salary_tranche1(self) -> None:
        """DIRIGENTE first tranche (2019-12-19): 3616.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert lv.base_salary.value_at(date(2019, 12, 19)) == Decimal("3616.60")

    def test_dirigenza_sanitaria_area_sanita_aran_salary_tranche2(self) -> None:
        """DIRIGENTE second tranche (1/1/2024): 3846.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("3846.60")

    def test_dirigenza_sanitaria_area_sanita_aran_level_ordering(self) -> None:
        """DIRIGENTE is both highest-order and lowest-order (single level)."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["DIRIGENTE"] == max(orders.values())
        assert orders["DIRIGENTE"] == min(orders.values())

    def test_dirigenza_sanitaria_area_sanita_aran_additional_months(
        self,
    ) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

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

    def test_dirigenza_sanitaria_area_sanita_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_dirigenza_sanitaria_area_sanita_aran_seniority_cadence(
        self,
    ) -> None:
        """Seniority: maximum_count=0 (no automatic scatti per dirigenza)."""
        ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 1
        assert si.maximum_count == 0


@pytest.mark.census("dirigenza-funzioni-locali-aran")
class TestLoadDirigenzaFunzioniLocaliAran:
    """Tests for CCNL Area Dirigenza Funzioni Locali 2022-2024 (S125)."""

    def test_dirigenza_funzioni_locali_aran_loads(self) -> None:
        """File loads and has correct id and CNEL code."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        assert ccnl.meta.ccnl_id == "dirigenza-funzioni-locali-aran"
        assert ccnl.meta.cnel_code == "S125"

    def test_dirigenza_funzioni_locali_aran_has_2_levels(self) -> None:
        """DIRIGENTE and the segretari of fascia C (Art. 35, 40.004,59 a year)."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        assert {lv.code for lv in ccnl.levels} == {"DIRIGENTE", "SEGRETARIO_C"}
        segretario = ccnl.level_by_code("SEGRETARIO_C")
        assert segretario.base_salary.value_at(date(2024, 1, 1)) == Decimal("3077.28")

    def test_dirigenza_funzioni_locali_aran_salary_tranche1(self) -> None:
        """DIRIGENTE first tranche (2020-12-17): 3616.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert lv.base_salary.value_at(date(2020, 12, 17)) == Decimal("3616.60")

    def test_dirigenza_funzioni_locali_aran_salary_tranche2(self) -> None:
        """DIRIGENTE second tranche (1/1/2024): 3846.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        lv = ccnl.level_by_code("DIRIGENTE")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("3846.60")

    def test_dirigenza_funzioni_locali_aran_level_ordering(self) -> None:
        """The fascia C segretari below DIRIGENTE."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["SEGRETARIO_C"] < orders["DIRIGENTE"]

    def test_dirigenza_funzioni_locali_aran_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_dirigenza_funzioni_locali_aran_hourly_divisor(self) -> None:
        """Hourly divisor: 165 (38h/week, SIMPLIFICATION)."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(165)

    def test_dirigenza_funzioni_locali_aran_only_the_advance(self) -> None:
        """The posizione is variable: the advance is the one fixed allowance."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        for lv in ccnl.levels:
            codes = [a.code for a in lv.fixed_allowances]
            assert codes == ["ANTICIPAZIONE_2025_2027"]

    def test_dirigenza_funzioni_locali_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_dirigenza_funzioni_locali_aran_seniority_cadence(self) -> None:
        """Seniority: maximum_count=0 (no automatic scatti per dirigenza)."""
        ccnl = load_ccnl("dirigenza-funzioni-locali-aran")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 1
        assert si.maximum_count == 0


class TestLoadDirigenzaFunzioniCentraliAran:
    """Tests for CCNL Area Dirigenza Funzioni Centrali 2022-2024 (S025)."""

    @pytest.mark.parametrize(
        ("code", "day", "expected"),
        [
            # 39803.20 / 13 under the CCNL of 16 November 2023
            ("PRIMA_FASCIA", date(2023, 12, 1), "3061.78"),
            # + 215.00 from 2024: 42598.20 / 13
            ("PRIMA_FASCIA", date(2026, 3, 1), "3276.78"),
            # 13345.11 / 13, then + 90.00: 14515.11 / 13
            ("SECONDA_FASCIA", date(2023, 12, 1), "1026.55"),
            ("SECONDA_FASCIA", date(2026, 3, 1), "1116.55"),
        ],
    )
    def test_dirigenza_fc_position_pay_fixed_part(
        self, code: str, day: date, expected: str
    ) -> None:
        """Art. 23 and 26 cc. 4-5 of the CCNL 2022-2024, on 13 months."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        level = next(lv for lv in ccnl.levels if lv.code == code)
        allowance = level.fixed_allowances[0]
        assert allowance.code == "POSIZIONE_FISSA"
        assert allowance.monthly.value_at(day) == Decimal(expected)

    def test_dirigenza_funzioni_centrali_aran_loads(self) -> None:
        """File loads and has correct id and CNEL code."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        assert ccnl.meta.ccnl_id == "dirigenza-funzioni-centrali-aran"
        assert ccnl.meta.cnel_code == "S025"

    def test_dirigenza_funzioni_centrali_aran_has_3_levels(self) -> None:
        """Contract covers both general fasce and the healthcare managers."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        assert len(ccnl.levels) == 3
        assert {lv.code for lv in ccnl.levels} == {
            "PRIMA_FASCIA",
            "SECONDA_FASCIA",
            "DIRIGENTE_SANITARIO",
        }

    def test_dirigenza_funzioni_centrali_aran_salary_tranche1(self) -> None:
        """SECONDA_FASCIA first tranche (2023-11-16): 3616.60 EUR/month."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        lv = ccnl.level_by_code("SECONDA_FASCIA")
        assert lv.base_salary.value_at(date(2023, 11, 16)) == Decimal("3616.60")

    def test_dirigenza_funzioni_centrali_aran_salary_tranche2(self) -> None:
        """PRIMA_FASCIA second tranche (1/1/2024): 4908.30 EUR/month."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        lv = ccnl.level_by_code("PRIMA_FASCIA")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("4908.30")

    def test_dirigenza_funzioni_centrali_aran_level_ordering(self) -> None:
        """Healthcare managers precede the second and first fascia."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders == {
            "DIRIGENTE_SANITARIO": 0,
            "SECONDA_FASCIA": 1,
            "PRIMA_FASCIA": 2,
        }

    def test_dirigenza_funzioni_centrali_aran_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_dirigenza_funzioni_centrali_aran_hourly_divisor(self) -> None:
        """Hourly divisor: 165 (38h/week, SIMPLIFICATION)."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(165)

    def test_dirigenza_funzioni_centrali_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_dirigenza_funzioni_centrali_aran_seniority_cadence(self) -> None:
        """Seniority: maximum_count=0 (no automatic scatti)."""
        ccnl = load_ccnl("dirigenza-funzioni-centrali-aran")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 1
        assert si.maximum_count == 0
