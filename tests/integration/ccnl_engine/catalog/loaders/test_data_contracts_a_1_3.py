"""Bundled CCNL data files load with their expected values.

Covers Logistica Trasporto Confetra, Multiservizi Anip, Studi Professionali
Confprofessioni, Bancari Abi.
"""

from datetime import date
from decimal import Decimal

from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.catalog.loaders import load_ccnl


class TestLoadLogisticaTrasportoConfetra:
    """Tests for CCNL Logistica, Trasporto Merci e Spedizione (I100)."""

    def test_logistica_trasporto_confetra_loads(self) -> None:
        """CCNL id must be logistica-trasporto-confetra, CNEL code I100."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        assert ccnl.meta.ccnl_id == "logistica-trasporto-confetra"
        assert ccnl.meta.cnel_code == "I100"

    def test_logistica_trasporto_confetra_has_10_levels(self) -> None:
        """The 2025-only junior level is included with the nine lasting levels."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        assert len(ccnl.levels) == 10
        codes = {lv.code for lv in ccnl.levels}
        assert codes == {"Q", "1", "2", "3S", "3", "4", "4J", "5", "6", "6J"}
        junior = ccnl.level_by_code("6J")
        assert junior.transition_to == "6"
        assert junior.transition_after_months is None
        assert [
            (band.hired_from, band.after_months)
            for band in junior.transition_hire_bands
        ] == [
            (date(2018, 1, 1), 24),
            (date(2019, 1, 1), 18),
            (date(2020, 1, 1), 12),
        ]
        assert junior.transition_by == date(2026, 1, 1)

    def test_logistica_trasporto_confetra_level_3s_salary_jan2025(self) -> None:
        """3S minimo at the first tranche (Jan 2025): 1930.37, the EPA apart."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        lv = next(lvl for lvl in ccnl.levels if lvl.code == "3S")
        assert lv.base_salary.value_at(date(2025, 1, 1)) == Decimal("1930.37")

    def test_logistica_trasporto_confetra_level_3s_salary_jan2026(self) -> None:
        """3S minimo at the second tranche (Jan 2026): 1970.37, the EPA apart."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        lv = next(lvl for lvl in ccnl.levels if lvl.code == "3S")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1970.37")

    def test_logistica_trasporto_confetra_level_ordering(self) -> None:
        """Quadro has the highest order, and junior 6J the lowest."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        by_order = sorted(ccnl.levels, key=lambda lv: lv.order)
        assert by_order[0].code == "6J"
        assert by_order[1].code == "6"
        assert by_order[-1].code == "Q"

    def test_logistica_trasporto_confetra_additional_months(self) -> None:
        """14 additional months (tredicesima Art. 18 + quattordicesima Art. 19)."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        am = ccnl.parameters.additional_months
        assert am.value_at(date(2026, 1, 1)) == Decimal(14)

    def test_logistica_trasporto_confetra_hourly_divisor(self) -> None:
        """Hourly divisor must be 168 (Art. 61 co.3 testo unico Sept 2025)."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        assert ccnl.parameters.hourly_divisor.periods[0].value == Decimal(168)

    def test_logistica_trasporto_confetra_fixed_allowances(self) -> None:
        """Every level holds the EPA and the EDRs of 2011 and 2021 (4J, 6J no 2011).

        The EDR of 2011 has the amount of each section; every level holds the
        elemento perequativo, the 4% of the workers who handle money, the canteen
        allowance and the on-call month of the Sezione seconda and the indennità
        of the special transports, and the levels of impiegati the 5% of the
        cassiere.  The Quadri also hold 51.65 of indennità di funzione.
        """
        ccnl = load_ccnl("logistica-trasporto-confetra")
        codes = {lv.code: {a.code for a in lv.fixed_allowances} for lv in ccnl.levels}
        every = {"EPA", "EDR_2021", "ELEMENTO_PEREQUATIVO"}
        every |= {"MANEGGIO_DENARO", "MANEGGIO_DENARO_SEZIONE_SECONDA"}
        every |= {"INDENNITA_TRASPORTI_SPECIALI", "INDENNITA_MENSA_SEZIONE_SECONDA"}
        every |= {"REPERIBILITA_SEZIONE_SECONDA"}
        edr = {"EDR_2011", "EDR_2011_SEZIONE_SECONDA"}
        cashier = {"INDENNITA_CASSA", "INDENNITA_CASSA_SEZIONE_SECONDA"}
        assert codes.pop("Q") == every | edr | cashier | {"IND_FUN"}
        assert codes.pop("4J") == every
        assert codes.pop("6J") == every
        assert codes.pop("6") == every | edr
        junior = {a.code: a for a in ccnl.level_by_code("6J").fixed_allowances}
        assert junior["EDR_2021"].monthly.value_at(date(2025, 11, 1)) == Decimal("7.58")
        assert all(c == every | edr | cashier for c in codes.values())
        quadro = {a.code: a for a in ccnl.level_by_code("Q").fixed_allowances}[
            "IND_FUN"
        ]
        assert quadro.monthly.value_at(date(2026, 1, 1)) == Decimal("51.65")

    def test_logistica_trasporto_confetra_tax_sector(self) -> None:
        """CCNL must declare tax_sector INDUSTRIA."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        assert ccnl.meta.tax_sector == TaxSector.INDUSTRIA

    def test_logistica_trasporto_confetra_seniority_cadence(self) -> None:
        """Seniority increments: biennale (24 months), maximum 5 scatti."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 5

    def test_logistica_trasporto_confetra_apprenticeship_all_levels(self) -> None:
        """Tabella A: levels 1-6, 3S, 4J, 6J at 75/85/100%; Tabella B beside it."""
        ccnl = load_ccnl("logistica-trasporto-confetra")
        names = [t.name for t in ccnl.apprenticeship]
        assert names == ["standard", "profili_artigiani"]
        track = ccnl.apprenticeship[0]
        assert track.name == "standard"
        assert set(track.destination_levels) == {
            "1",
            "2",
            "3",
            "3S",
            "4",
            "4J",
            "5",
            "6",
            "6J",
        }
        pcts = [p.percentage for p in track.periods]
        assert pcts[0] == Decimal("0.75")
        assert pcts[1] == Decimal("0.85")
        assert pcts[2] == Decimal("1.00")
        assert track.periods[-1].months_until is None


class TestLoadMultiserviziAnip:
    """Tests for CCNL Multiservizi K511 (ANIP-Confindustria) data file."""

    def test_multiservizi_anip_loads(self) -> None:
        """File must load and carry the correct id and CNEL code."""
        ccnl = load_ccnl("multiservizi-anip")
        assert ccnl.meta.ccnl_id == "multiservizi-anip"
        assert ccnl.meta.cnel_code == "K511"

    def test_multiservizi_anip_has_10_levels(self) -> None:
        """Must have exactly 10 levels including par sub-levels."""
        ccnl = load_ccnl("multiservizi-anip")
        assert len(ccnl.levels) == 10
        codes = {lv.code for lv in ccnl.levels}
        assert codes == {"1", "2", "2par115", "3", "4par125", "4", "5", "6", "7", "Q"}

    def test_multiservizi_anip_level4_salary_tranche1(self) -> None:
        """Level 4 paga base at first tranche (July 2021) = 821.08."""
        ccnl = load_ccnl("multiservizi-anip")
        lvl = next(lv for lv in ccnl.levels if lv.code == "4")
        assert lvl.base_salary.value_at(date(2021, 7, 1)) == Decimal("821.08")

    def test_multiservizi_anip_level4_salary_tranche2(self) -> None:
        """Level 4 stays on the signed July 2025 tranche in May 2026."""
        ccnl = load_ccnl("multiservizi-anip")
        lvl = next(lv for lv in ccnl.levels if lv.code == "4")
        assert lvl.base_salary.value_at(date(2026, 5, 1)) == Decimal("915.03")

    def test_multiservizi_anip_level_ordering(self) -> None:
        """Level 1 must be lowest order; Q must be highest order."""
        ccnl = load_ccnl("multiservizi-anip")
        by_order = sorted(ccnl.levels, key=lambda lv: lv.order)
        assert by_order[0].code == "1"
        assert by_order[-1].code == "Q"

    def test_multiservizi_anip_additional_months(self) -> None:
        """14 additional months (tredicesima + quattordicesima)."""
        ccnl = load_ccnl("multiservizi-anip")
        am = ccnl.parameters.additional_months
        assert am.value_at(date(2026, 5, 1)) == Decimal(14)

    def test_multiservizi_anip_hourly_divisor(self) -> None:
        """Hourly divisor must be 173 per CCNL text."""
        ccnl = load_ccnl("multiservizi-anip")
        assert ccnl.parameters.hourly_divisor.periods[0].value == Decimal(173)

    def test_multiservizi_anip_split_model_allowances(self) -> None:
        """Split model: every level must have contingenza and EDR allowances."""
        ccnl = load_ccnl("multiservizi-anip")
        for lv in ccnl.levels:
            codes = {a.code for a in lv.fixed_allowances}
            assert "CONTINGENZA" in codes, f"level {lv.code} missing CONTINGENZA"
            assert "EDR" in codes, f"level {lv.code} missing EDR"

    def test_multiservizi_anip_tax_sector(self) -> None:
        """CCNL must declare tax_sector TERZIARIO (CNEL K-prefix contract)."""
        ccnl = load_ccnl("multiservizi-anip")
        assert ccnl.meta.tax_sector == TaxSector.TERZIARIO

    def test_multiservizi_anip_seniority_cadence(self) -> None:
        """Seniority: biennale cadence (24 months), maximum 8 scatti."""
        ccnl = load_ccnl("multiservizi-anip")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 8


class TestLoadStudiProfessionaliConfprofessioni:
    """Tests for CCNL Studi Professionali — Confprofessioni (H442)."""

    def test_studi_professionali_confprofessioni_loads(self) -> None:
        """CCNL must load with correct id and CNEL code."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        assert ccnl.meta.ccnl_id == "studi-professionali-confprofessioni"
        assert ccnl.meta.cnel_code == "H442"

    def test_studi_professionali_confprofessioni_has_8_levels(self) -> None:
        """CCNL must have exactly 8 levels: 5, 4, 4S, 3, 3S, 2, 1, Q."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        codes = {lv.code for lv in ccnl.levels}
        assert len(ccnl.levels) == 8
        assert codes == {"5", "4", "4S", "3", "3S", "2", "1", "Q"}

    def test_studi_professionali_confprofessioni_level4_salary_tranche1(
        self,
    ) -> None:
        """Level 4 minimo tabellare at tranche 1 (2024-03-01): 1511.28."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        level = next(lv for lv in ccnl.levels if lv.code == "4")
        assert level.base_salary.value_at(date(2024, 3, 1)) == Decimal("1511.28")

    def test_studi_professionali_confprofessioni_level4_salary_tranche3(
        self,
    ) -> None:
        """Level 4 minimo tabellare at tranche 3 (2025-10-01): 1595.42."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        level = next(lv for lv in ccnl.levels if lv.code == "4")
        assert level.base_salary.value_at(date(2026, 1, 1)) == Decimal("1595.42")

    def test_studi_professionali_confprofessioni_level_ordering(self) -> None:
        """Level 5 must be lowest (order 1), Q must be highest."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        by_order = sorted(ccnl.levels, key=lambda lv: lv.order)
        assert by_order[0].code == "5"
        assert by_order[-1].code == "Q"

    def test_studi_professionali_confprofessioni_additional_months(self) -> None:
        """14 additional months (tredicesima + quattordicesima)."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        am = ccnl.parameters.additional_months
        assert am.value_at(date(2026, 10, 1)) == Decimal(14)

    def test_studi_professionali_confprofessioni_hourly_divisor(self) -> None:
        """Hourly divisor must be 170 per Art. 45 and Art. 137 CCNL."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        assert ccnl.parameters.hourly_divisor.periods[0].value == Decimal(170)

    def test_studi_professionali_confprofessioni_no_fixed_allowances(
        self,
    ) -> None:
        """Conglobated model: standard levels have no unconditional allowances.

        Levels 1, 2, 3S carry the ENAC role-scoped allowance (role
        'confedertecnica_pre_2004', Art. 141) which is excluded here.
        """
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        for lv in ccnl.levels:
            unconditional = [a for a in lv.fixed_allowances if a.role is None]
            assert unconditional == [], f"level {lv.code} has unconditional allowances"

    def test_studi_professionali_confprofessioni_tax_sector(self) -> None:
        """CCNL must declare tax_sector TERZIARIO (CNEL H-prefix contract)."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        assert ccnl.meta.tax_sector == TaxSector.TERZIARIO

    def test_studi_professionali_confprofessioni_seniority_cadence(
        self,
    ) -> None:
        """Seniority: triennale cadence (36 months), maximum 8 scatti."""
        ccnl = load_ccnl("studi-professionali-confprofessioni")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 36
        assert si.maximum_count == 8


class TestLoadBancariAbi:
    """Tests for CCNL Bancari ABI (J241) data file."""

    def test_bancari_abi_loads(self) -> None:
        """Loads bancari-abi and verifies id and CNEL code J241."""
        ccnl = load_ccnl("bancari-abi")
        assert ccnl.meta.ccnl_id == "bancari-abi"
        assert ccnl.meta.cnel_code == "J241"

    def test_bancari_abi_has_9_levels(self) -> None:
        """Nine levels: QD4, QD3, QD2, QD1, 3A4, 3A3, 3A2, 3A1, 1e2A."""
        ccnl = load_ccnl("bancari-abi")
        codes = {lv.code for lv in ccnl.levels}
        assert len(ccnl.levels) == 9
        assert codes == {
            "QD4",
            "QD3",
            "QD2",
            "QD1",
            "3A4",
            "3A3",
            "3A2",
            "3A1",
            "1e2A",
        }

    def test_bancari_abi_level_3a3_salary_tranche1(self) -> None:
        """Level 3A3 conglobato at tranche 1 (2023-12-01): 2899.88."""
        ccnl = load_ccnl("bancari-abi")
        level = next(lv for lv in ccnl.levels if lv.code == "3A3")
        assert level.base_salary.value_at(date(2023, 12, 1)) == Decimal("2899.88")

    def test_bancari_abi_level_3a3_salary_tranche2(self) -> None:
        """Level 3A3 conglobato at tranche 2 (2024-09-01): 2986.15."""
        ccnl = load_ccnl("bancari-abi")
        level = next(lv for lv in ccnl.levels if lv.code == "3A3")
        assert level.base_salary.value_at(date(2024, 9, 1)) == Decimal("2986.15")

    def test_bancari_abi_level_ordering(self) -> None:
        """1e2A must be lowest (order 1), QD4 must be highest."""
        ccnl = load_ccnl("bancari-abi")
        by_order = sorted(ccnl.levels, key=lambda lv: lv.order)
        assert by_order[0].code == "1e2A"
        assert by_order[-1].code == "QD4"

    def test_bancari_abi_additional_months(self) -> None:
        """13 additional months (tredicesima only)."""
        ccnl = load_ccnl("bancari-abi")
        am = ccnl.parameters.additional_months
        assert am.value_at(date(2026, 1, 1)) == Decimal(13)

    def test_bancari_abi_hourly_divisor(self) -> None:
        """Hourly divisor 360 x daily hours / 13: 7,5 hours, 7,4 from 2024-07-01."""
        ccnl = load_ccnl("bancari-abi")
        divisor = ccnl.parameters.hourly_divisor
        assert len(divisor.periods) == 2
        assert divisor.periods[0].value == Decimal("207.69")
        assert divisor.periods[1].value == Decimal("204.92")

    def test_bancari_abi_allowances_need_a_role(self) -> None:
        """An allowance needs a stated duty, the guarantee a firm without premium."""
        ccnl = load_ccnl("bancari-abi")
        for lv in ccnl.levels:
            without = [a for a in lv.fixed_allowances if a.role is None]
            assert {a.code for a in without} <= {"ABI_GUARANTEE"}
            assert all(a.replaced_by == "second_level_premium" for a in without)
            assert not any(a.paid_when_unstated for a in without)

    def test_bancari_abi_tax_sector(self) -> None:
        """CCNL must declare tax_sector CREDITO (ABI banking sector)."""
        ccnl = load_ccnl("bancari-abi")
        assert ccnl.meta.tax_sector == TaxSector.CREDITO

    def test_bancari_abi_seniority_cadence(self) -> None:
        """Seniority: triennale cadence (36 months), maximum 8 scatti."""
        ccnl = load_ccnl("bancari-abi")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 36
        assert si.maximum_count == 8
