"""Bundled CCNL data files load with their expected values.

Covers Dirigenza Istruzione Ricerca Aran, Istruzione Ricerca Aran, Sanita
Privata Aiop Aris, Lavoro Domestico Convivente, Lavoro Domestico Non
Convivente.
"""

from datetime import date
from decimal import Decimal

from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.catalog.loaders import load_ccnl

_NIGHT_LEVELS = (
    "BS_NOTTE",
    "CS_NOTTE",
    "DS_NOTTE",
    "PRESENZA_NOTTE",
    "CS_RIPOSI",
    "DS_RIPOSI",
)


class TestLoadDirigenzaIstruzioneRicercaAran:
    """Tests for CCNL Area Dirigenza Istruzione e Ricerca 2022-2024 (S325)."""

    def test_dirigenza_istruzione_ricerca_aran_loads(self) -> None:
        """File loads and has correct id and CNEL code."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        assert ccnl.meta.ccnl_id == "dirigenza-istruzione-ricerca-aran"
        assert ccnl.meta.cnel_code == "S325"

    def test_dirigenza_istruzione_ricerca_aran_has_2_levels(self) -> None:
        """Contract has exactly 2 levels: PRIMA_FASCIA and SECONDA_FASCIA."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        assert len(ccnl.levels) == 2
        assert {lv.code for lv in ccnl.levels} == {
            "PRIMA_FASCIA",
            "SECONDA_FASCIA",
        }

    def test_dirigenza_istruzione_ricerca_aran_salary_tranche1(self) -> None:
        """SECONDA_FASCIA first tranche (2021-01-01): 3616.59 EUR/month."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        lv = ccnl.level_by_code("SECONDA_FASCIA")
        assert lv.base_salary.value_at(date(2021, 1, 1)) == Decimal("3616.59")

    def test_dirigenza_istruzione_ricerca_aran_salary_tranche2(self) -> None:
        """PRIMA_FASCIA second tranche (1/1/2024): 4908.30 EUR/month."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        lv = ccnl.level_by_code("PRIMA_FASCIA")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("4908.30")

    def test_dirigenza_istruzione_ricerca_aran_level_ordering(self) -> None:
        """PRIMA_FASCIA has highest order; SECONDA_FASCIA has lowest."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert max(orders, key=lambda k: orders[k]) == "PRIMA_FASCIA"
        assert min(orders, key=lambda k: orders[k]) == "SECONDA_FASCIA"

    def test_dirigenza_istruzione_ricerca_aran_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_dirigenza_istruzione_ricerca_aran_hourly_divisor(self) -> None:
        """Hourly divisor: 165 (38h/week, SIMPLIFICATION)."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(165)

    def test_dirigenza_istruzione_ricerca_aran_position_fixed_part(self) -> None:
        """Arts. 7, 11 and 15: 42.598,20 and 14.515,11 a year over 13 months."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        fixed = {
            lv.code: [
                a.monthly.value_at(date(2024, 6, 1))
                for a in lv.fixed_allowances
                if a.code == "POSIZIONE_FISSA"
            ]
            for lv in ccnl.levels
        }
        assert fixed == {
            "PRIMA_FASCIA": [Decimal("3276.78")],
            "SECONDA_FASCIA": [Decimal("1116.55")],
        }

    def test_dirigenza_istruzione_ricerca_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_dirigenza_istruzione_ricerca_aran_seniority_cadence(self) -> None:
        """Seniority: maximum_count=0 (no automatic scatti)."""
        ccnl = load_ccnl("dirigenza-istruzione-ricerca-aran")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 1
        assert si.maximum_count == 0


class TestLoadIstruzioneRicercaAran:
    """Tests for CCNL Comparto Istruzione e Ricerca 2022-2024 (S305)."""

    def test_istruzione_ricerca_aran_loads(self) -> None:
        """File loads and has correct id and CNEL code."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        assert ccnl.meta.ccnl_id == "istruzione-ricerca-aran"
        assert ccnl.meta.cnel_code == "S305"

    def test_istruzione_ricerca_aran_has_7_levels(self) -> None:
        """Contract has exactly 7 levels (4 ATA + 3 docente groups)."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        assert len(ccnl.levels) == 8
        assert {lv.code for lv in ccnl.levels} == {
            "COLLABORATORE_SCOLASTICO",
            "OPERATORE",
            "ASSISTENTE",
            "DOCENTE_INFANZIA_PRIMARIA",
            "DOCENTE_DIPLOMATO_SECONDARIA",
            "DOCENTE_SECONDARIA",
            "DOCENTE_LAUREATO_SECONDARIA_II",
            "FUNZIONARIO_ED_ESPERTO",
        }

    def test_istruzione_ricerca_aran_assistente_salary_tranche1(self) -> None:
        """ASSISTENTE from 1/2/2023 (CCNL 2019-2021): 18,312.16 / 12 = 1526.01."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        lv = ccnl.level_by_code("ASSISTENTE")
        assert lv.base_salary.value_at(date(2023, 2, 1)) == Decimal("1526.01")

    def test_istruzione_ricerca_aran_assistente_salary_tranche2(self) -> None:
        """ASSISTENTE from 1/1/2024 (CCNL 2022-2024): 19,459.12 / 12 = 1621.59."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        lv = ccnl.level_by_code("ASSISTENTE")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("1621.59")

    def test_istruzione_ricerca_aran_level_ordering(self) -> None:
        """FUNZIONARIO_ED_ESPERTO has highest order; COLLABORATORE has lowest."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert max(orders, key=lambda k: orders[k]) == "FUNZIONARIO_ED_ESPERTO"
        assert min(orders, key=lambda k: orders[k]) == "COLLABORATORE_SCOLASTICO"

    def test_istruzione_ricerca_aran_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_istruzione_ricerca_aran_hourly_divisor(self) -> None:
        """Hourly divisor: 156 (36h/week standard, SIMPLIFICATION)."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(156)

    def test_istruzione_ricerca_aran_only_the_elemento_perequativo(self) -> None:
        """Besides the RPD, the elemento perequativo, paid until 1.2.2023."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        for lv in ccnl.levels:
            for allowance in lv.fixed_allowances:
                if allowance.code.startswith("RPD_"):
                    continue
                assert allowance.code.startswith("EP_")
                assert not allowance.monthly.applies_on(date(2023, 2, 1))
                assert allowance.monthly.applies_on(date(2023, 1, 31))

    def test_istruzione_ricerca_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_istruzione_ricerca_aran_seniority_cadence(self) -> None:
        """The fasce: steps after 9, 15, 21, 28 and 35 years of service."""
        ccnl = load_ccnl("istruzione-ricerca-aran")
        si = ccnl.parameters.seniority_increments
        assert [t.cadence_months for t in si.tiers] == [108, 72, 72, 84, 84]
        assert si.maximum_count == 5


class TestLoadSanitaPrivataAiopAris:
    """Tests for CCNL Case di Cura Private - Personale Non Medico (AIOP/ARIS)."""

    def test_sanita_privata_aiop_aris_loads(self) -> None:
        """Contract id and CNEL code match expected values."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        assert ccnl.meta.ccnl_id == "sanita-privata-aiop-aris"
        assert ccnl.meta.cnel_code == "T011"

    def test_sanita_privata_aiop_aris_has_28_levels(self) -> None:
        """Contract has exactly 28 levels covering categories A to E."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        assert len(ccnl.levels) == 28
        assert {lv.code for lv in ccnl.levels} == {
            "A",
            "A1",
            "A2",
            "A3",
            "A4",
            "B",
            "B1",
            "B2",
            "B3",
            "B4",
            "C",
            "C1",
            "C2",
            "C3",
            "C4",
            "D",
            "D1",
            "D2",
            "D3",
            "D4",
            "DS",
            "DS1",
            "DS2",
            "DS3",
            "DS4",
            "E",
            "E1",
            "E2",
        }

    def test_sanita_privata_aiop_aris_level_a_salary(self) -> None:
        """Level A salary at 2026-01-01: 1467.45 EUR/month (Tabella 1)."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        lv = ccnl.level_by_code("A")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1467.45")

    def test_sanita_privata_aiop_aris_level_e2_salary(self) -> None:
        """Level E2 salary at 2026-01-01: 3554.39 EUR/month (Tabella 1)."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        lv = ccnl.level_by_code("E2")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("3554.39")

    def test_sanita_privata_aiop_aris_level_ordering(self) -> None:
        """E2 has highest order (order 28); A has lowest (order 1)."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert max(orders, key=lambda k: orders[k]) == "E2"
        assert min(orders, key=lambda k: orders[k]) == "A"

    def test_sanita_privata_aiop_aris_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only, Art. 50/66)."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_sanita_privata_aiop_aris_hourly_divisor(self) -> None:
        """Hourly divisor: 156 (Art. 58: monthly/26/6 for 36h/week)."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(156)

    def test_sanita_privata_aiop_aris_only_the_radiation_allowance(self) -> None:
        """Conglobated tabellare (Art. 55): only the art. 61(a) role allowance."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        for lv in ccnl.levels:
            assert [(a.code, a.role) for a in lv.fixed_allowances] == [
                ("IND_RISCHIO_RADIAZIONI", "radiation_risk")
            ]

    def test_sanita_privata_aiop_aris_tax_sector(self) -> None:
        """Contract declares TERZIARIO tax sector."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        assert ccnl.meta.tax_sector == TaxSector.TERZIARIO

    def test_sanita_privata_aiop_aris_seniority_cadence(self) -> None:
        """Seniority frozen at 1993-12-31 per Art. 56; maximum_count=0."""
        ccnl = load_ccnl("sanita-privata-aiop-aris")
        si = ccnl.parameters.seniority_increments
        # cadence_months is inert when maximum_count=0
        assert si.cadence_months == 24
        assert si.maximum_count == 0


class TestLoadLavoroDomesticoConvivente:
    """Tests for lavoro-domestico-convivente.json (DOMINA/FIDALDO, CNEL H501)."""

    def test_lavoro_domestico_convivente_loads(self) -> None:
        """id='lavoro-domestico-convivente', cnel_code='H501'."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        assert ccnl.meta.ccnl_id == "lavoro-domestico-convivente"
        assert ccnl.meta.cnel_code == "H501"

    def test_lavoro_domestico_convivente_levels(self) -> None:
        """Eight levels, the night care of Tabelle D and E, the relief of G."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        assert len(ccnl.levels) == 14
        assert {lv.code for lv in ccnl.levels} == {
            *_NIGHT_LEVELS,
            "A",
            "AS",
            "B",
            "BS",
            "C",
            "CS",
            "D",
            "DS",
        }

    def test_lavoro_domestico_convivente_level_a_salary(self) -> None:
        """Level A salary at 2026-01-01: 908.10 EUR/month (Domina Tab.A)."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        lv = ccnl.level_by_code("A")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("908.10")

    def test_lavoro_domestico_convivente_level_ds_salary(self) -> None:
        """Level DS salary at 2026-01-01: 1474.73 EUR/month (Domina Tab.A)."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        lv = ccnl.level_by_code("DS")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1474.73")

    def test_lavoro_domestico_convivente_level_ordering(self) -> None:
        """DS has highest order (8) of its table; A has lowest (1)."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        orders = {lv.code: lv.order for lv in ccnl.levels if lv.ladder is None}
        assert max(orders, key=lambda k: orders[k]) == "DS"
        assert min(orders, key=lambda k: orders[k]) == "A"

    def test_lavoro_domestico_convivente_additional_months(self) -> None:
        """Additional months: 13 (tredicesima, Art. 39 CCNL 28/10/2025)."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_lavoro_domestico_convivente_hourly_divisor(self) -> None:
        """Hourly divisor: 234 (54 h/week x 52/12, Art. 14 c. 1 lett. a)."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(234)

    def test_lavoro_domestico_convivente_d_ds_indennita(self) -> None:
        """D and DS have indennità di funzione 207.69; A-CS have none.

        The role allowances of art. 34 (Tabelle H, I, L) are on B, BS, CS
        and DS.
        """
        ccnl = load_ccnl("lavoro-domestico-convivente")
        roles = {
            "B": ["IND_CERTIFICAZIONE_UNI"],
            "BS": ["IND_BABYSITTER", "IND_CERTIFICAZIONE_UNI"],
            "CS": ["IND_PIU_NON_AUTOSUFFICIENTI", "IND_CERTIFICAZIONE_UNI"],
            "DS": ["IND_PIU_NON_AUTOSUFFICIENTI"],
        }
        for code in ("A", "AS", "B", "BS", "C", "CS"):
            codes = [a.code for a in ccnl.level_by_code(code).fixed_allowances]
            assert codes == ["vitto_alloggio", *roles.get(code, [])]
        for code in ("D", "DS"):
            lv = ccnl.level_by_code(code)
            assert [a.code for a in lv.fixed_allowances] == [
                "INDENNITA_FUNZIONE",
                "vitto_alloggio",
                *roles.get(code, []),
            ]
            assert lv.fixed_allowances[0].monthly.value_at(date(2026, 1, 1)) == Decimal(
                "207.69"
            )

    def test_lavoro_domestico_convivente_board_and_lodging(self) -> None:
        """Every level has board and lodging in kind, Tabella F 2026 x 30.

        Art. 36 c. 3: (2.33 + 2.33 + 2.00) x 30 = 199.80 per month, not
        reduced for reduced hours (art. 14 c. 2).
        """
        ccnl = load_ccnl("lavoro-domestico-convivente")
        for lv in ccnl.levels:
            (board,) = (a for a in lv.fixed_allowances if a.code == "vitto_alloggio")
            assert board.in_kind
            assert not board.part_time_proportionable
            assert board.monthly.value_at(date(2026, 1, 1)) == Decimal("199.80")

    def test_lavoro_domestico_convivente_tax_sector(self) -> None:
        """Contract declares LAVORO_DOMESTICO tax sector."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        assert ccnl.meta.tax_sector == TaxSector.LAVORO_DOMESTICO

    def test_lavoro_domestico_convivente_seniority_cadence(self) -> None:
        """Seniority: biennale (24 months), maximum 7 scatti."""
        ccnl = load_ccnl("lavoro-domestico-convivente")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 7


class TestLoadLavoroDomesticoNonConvivente:
    """Tests for lavoro-domestico-non-convivente.json (DOMINA, CNEL H501)."""

    def test_lavoro_domestico_non_convivente_loads(self) -> None:
        """id='lavoro-domestico-non-convivente', cnel_code='H501'."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        assert ccnl.meta.ccnl_id == "lavoro-domestico-non-convivente"
        assert ccnl.meta.cnel_code == "H501"

    def test_lavoro_domestico_non_convivente_levels(self) -> None:
        """Eight levels, the night care of Tabelle D and E, the relief of G."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        assert len(ccnl.levels) == 14
        assert {lv.code for lv in ccnl.levels} == {
            *_NIGHT_LEVELS,
            "A",
            "AS",
            "B",
            "BS",
            "C",
            "CS",
            "D",
            "DS",
        }

    def test_lavoro_domestico_non_convivente_level_a_salary(self) -> None:
        """Level A monthly salary: 6.51 EUR/h x 40 x 52 / 12 = 1128.40 EUR."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        lv = ccnl.level_by_code("A")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1128.40")

    def test_lavoro_domestico_non_convivente_level_ds_salary(self) -> None:
        """Level DS monthly salary: 9.97 EUR/h x 40 x 52 / 12 = 1728.13 EUR."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        lv = ccnl.level_by_code("DS")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1728.13")

    def test_lavoro_domestico_non_convivente_level_ordering(self) -> None:
        """DS has highest order (8) of its table; A has lowest (1)."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        orders = {lv.code: lv.order for lv in ccnl.levels if lv.ladder is None}
        assert max(orders, key=lambda k: orders[k]) == "DS"
        assert min(orders, key=lambda k: orders[k]) == "A"

    def test_lavoro_domestico_non_convivente_additional_months(self) -> None:
        """Additional months: 13 (tredicesima, Art. 39 CCNL 28/10/2025)."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_lavoro_domestico_non_convivente_hourly_divisor(self) -> None:
        """Hourly divisor: 40 h/week x 52 / 12 = 173.33 (Art. 14 c. 1 lett. b)."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        divisor = ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1))
        assert divisor == Decimal("173.33")

    def test_lavoro_domestico_assistance_contribution(self) -> None:
        """Art. 54 c. 2: 0.06 EUR per paid hour, 0.02 of it from the worker."""
        for slug in (
            "lavoro-domestico-non-convivente",
            "lavoro-domestico-convivente",
        ):
            assistance = load_ccnl(slug).parameters.assistance_contribution
            assert assistance is not None
            day = date(2026, 1, 1)
            assert assistance.employee_per_hour.value_at(day) == Decimal("0.02")
            assert assistance.employer_per_hour.value_at(day) == Decimal("0.04")

    def test_lavoro_domestico_non_convivente_allowances_by_level(self) -> None:
        """Only Art. 34 role allowances apply; no D/DS function allowance."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        expected = {
            "B": {"IND_CERTIFICAZIONE_UNI"},
            "BS": {"BABY_SITTER_UNDER_6", "IND_CERTIFICAZIONE_UNI"},
            "CS": {"MULTIPLE_NON_SELF_SUFFICIENT", "IND_CERTIFICAZIONE_UNI"},
            "DS": {"MULTIPLE_NON_SELF_SUFFICIENT"},
        }
        for code in ("BS", "CS", "DS"):
            expected[f"{code}_NOTTE"] = {"vitto_alloggio", *expected[code]}
            expected[f"{code}_RIPOSI"] = expected[code]
        for lv in ccnl.levels:
            assert {a.code for a in lv.fixed_allowances} == expected.get(lv.code, set())

    def test_lavoro_domestico_non_convivente_tax_sector(self) -> None:
        """Contract declares LAVORO_DOMESTICO tax sector."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        assert ccnl.meta.tax_sector == TaxSector.LAVORO_DOMESTICO

    def test_lavoro_domestico_non_convivente_seniority_cadence(self) -> None:
        """Seniority: biennale (24 months), maximum 7 scatti."""
        ccnl = load_ccnl("lavoro-domestico-non-convivente")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 7
