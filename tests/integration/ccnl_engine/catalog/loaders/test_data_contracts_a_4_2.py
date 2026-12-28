"""Bundled CCNL data files load with their expected values.

Covers Pelli Cuoio Industria Assopellettieri, Pubblici Esercizi Ristorazione
Fipe Angem, Agenzie Di Viaggio Fiavet, Terziario Confesercenti, Turismo
Federalberghi, Funzioni Centrali Aran, Calzaturiero Assocalzaturifici.
"""

from datetime import date
from decimal import Decimal

from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from ccnl_engine.catalog.loaders import load_ccnl


class TestLoadPelliCuoioIndustriaAssopellettieri:
    """Tests for CCNL Pelli e Cuoio Industria — Assopellettieri (D111)."""

    def test_pelli_cuoio_industria_assopellettieri_loads(self) -> None:
        """Contract loads with correct id and CNEL code D111."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        assert ccnl.meta.ccnl_id == "pelli-cuoio-industria-assopellettieri"
        assert ccnl.meta.cnel_code == "D111"

    def test_pelli_cuoio_industria_assopellettieri_has_7_levels(self) -> None:
        """Contract has exactly 7 levels: 1, 2, 3, 4, 4S, 5, 6."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        assert len(ccnl.levels) == 7
        codes = {lv.code for lv in ccnl.levels}
        assert codes == {"1", "2", "3", "4", "4S", "5", "6"}

    def test_pelli_cuoio_industria_assopellettieri_level4_salary_tranche1(
        self,
    ) -> None:
        """Level 4 first tranche (Apr 2023): 1810.42 EUR/month."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        lv = ccnl.level_by_code("4")
        assert lv.base_salary.value_at(date(2023, 6, 1)) == Decimal("1810.42")

    def test_pelli_cuoio_industria_assopellettieri_level4_salary_tranche2(
        self,
    ) -> None:
        """Level 4 second tranche (Dec 2023): 1873.70 EUR/month."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        lv = ccnl.level_by_code("4")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("1873.70")

    def test_pelli_cuoio_industria_assopellettieri_level_ordering(self) -> None:
        """Level 6 is highest order; level 1 is lowest order."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["6"] == max(orders.values())
        assert orders["1"] == min(orders.values())

    def test_pelli_cuoio_industria_assopellettieri_additional_months(
        self,
    ) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_pelli_cuoio_industria_assopellettieri_hourly_divisor(self) -> None:
        """Hourly divisor: 173 (Art. 35 CCNL CNEL PDF)."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(173)

    def test_pelli_cuoio_industria_assopellettieri_no_fixed_allowances(
        self,
    ) -> None:
        """Conglobated model: all levels have empty fixed_allowances."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        for lv in ccnl.levels:
            assert lv.fixed_allowances == ()

    def test_pelli_cuoio_industria_assopellettieri_tax_sector(self) -> None:
        """Contract declares INDUSTRIA tax sector."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        assert ccnl.meta.tax_sector == TaxSector.INDUSTRIA

    def test_pelli_cuoio_industria_assopellettieri_seniority_cadence(
        self,
    ) -> None:
        """Seniority: biennale (24 months), maximum 4 scatti."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 4

    def test_pelli_cuoio_industria_assopellettieri_apprenticeship_tracks(
        self,
    ) -> None:
        """6 under_classification tracks, one per destination level."""
        ccnl = load_ccnl("pelli-cuoio-industria-assopellettieri")
        assert len(ccnl.apprenticeship) == 6
        for track in ccnl.apprenticeship:
            assert isinstance(track, ApprenticeshipUnderClassification)
        dest_levels = {t.name: t.destination_levels for t in ccnl.apprenticeship}
        assert dest_levels["dest_6"] == ("6",)
        assert dest_levels["dest_2"] == ("2",)


class TestLoadPubbliciEserciziRistorazioneFipeAngem:
    """CCNL Pubblici Esercizi, Ristorazione Collettiva e Turismo (FIPE/ANGEM, H05Y)."""

    def test_pubblici_esercizi_fipe_angem_loads(self) -> None:
        """Contract loads with correct id and CNEL code."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        assert ccnl.meta.ccnl_id == "pubblici-esercizi-fipe-angem"
        assert ccnl.meta.cnel_code == "H05Y"

    def test_pubblici_esercizi_fipe_angem_has_10_levels(self) -> None:
        """Contract has exactly 10 levels: 1, 2, 3, 4, 5, 6, 6s, 7, Qa, Qb."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        assert len(ccnl.levels) == 10
        codes = {lv.code for lv in ccnl.levels}
        assert codes == {"1", "2", "3", "4", "5", "6", "6s", "7", "Qa", "Qb"}

    def test_pubblici_esercizi_fipe_angem_level4_salary_tranche1(self) -> None:
        """Level 4 first tranche (Jun 2024): 1612.69 EUR/month."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        lv = ccnl.level_by_code("4")
        assert lv.base_salary.value_at(date(2024, 6, 1)) == Decimal("1612.69")

    def test_pubblici_esercizi_fipe_angem_level4_salary_tranche2(self) -> None:
        """Level 4 second tranche (Jun 2026): 1692.69 EUR/month."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        lv = ccnl.level_by_code("4")
        assert lv.base_salary.value_at(date(2026, 6, 1)) == Decimal("1692.69")

    def test_pubblici_esercizi_fipe_angem_level_ordering(self) -> None:
        """Qa is highest-order level; 7 is lowest-order level."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["Qa"] == max(orders.values())
        assert orders["7"] == min(orders.values())

    def test_pubblici_esercizi_fipe_angem_additional_months(self) -> None:
        """Additional months: 14 (tredicesima + quattordicesima)."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            14
        )

    def test_pubblici_esercizi_fipe_angem_hourly_divisor(self) -> None:
        """Hourly divisor: 172 (Art. 160 CCNL FIPE/ANGEM 2024)."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(172)

    def test_pubblici_esercizi_fipe_angem_quadri_fixed_allowances(self) -> None:
        """Qa has IDF_A=75, Qb has IDF_B=70; all other levels have no allowances."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        qa = ccnl.level_by_code("Qa")
        qb = ccnl.level_by_code("Qb")
        assert len(qa.fixed_allowances) == 1
        assert qa.fixed_allowances[0].code == "IND_FUN"
        assert qa.fixed_allowances[0].monthly.value_at(date(2026, 1, 1)) == Decimal(
            "75.00"
        )
        assert len(qb.fixed_allowances) == 1
        assert qb.fixed_allowances[0].code == "IND_FUN"
        assert qb.fixed_allowances[0].monthly.value_at(date(2026, 1, 1)) == Decimal(
            "70.00"
        )
        for lv in ccnl.levels:
            if lv.code not in {"Qa", "Qb"}:
                assert lv.fixed_allowances == ()

    def test_pubblici_esercizi_fipe_angem_tax_sector(self) -> None:
        """Contract declares TERZIARIO tax sector."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        assert ccnl.meta.tax_sector == TaxSector.TERZIARIO

    def test_pubblici_esercizi_fipe_angem_seniority_cadence(self) -> None:
        """Seniority: quadriennale (48 months), maximum 6 scatti."""
        ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 48
        assert si.maximum_count == 6


class TestLoadAgenzieDiViaggioFiavet:
    """CCNL Agenzie di Viaggio e Turismo — Fiavet/Confcommercio (H052)."""

    def test_agenzie_viaggio_fiavet_loads(self) -> None:
        """Contract loads with id and CNEL code H052."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        assert ccnl.meta.ccnl_id == "agenzie-viaggio-fiavet"
        assert ccnl.meta.cnel_code == "H052"

    def test_agenzie_viaggio_fiavet_has_10_levels(self) -> None:
        """Contract has exactly 10 levels: QA QB 1 2 3 4 5 6S 6 7."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        assert len(ccnl.levels) == 10
        codes = {lv.code for lv in ccnl.levels}
        assert codes == {"QA", "QB", "1", "2", "3", "4", "5", "6S", "6", "7"}

    def test_agenzie_viaggio_fiavet_level4_salary_tranche1(self) -> None:
        """Level 4 first tranche (Jun 2024): 1550.69 EUR/month."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        lv = ccnl.level_by_code("4")
        assert lv.base_salary.value_at(date(2024, 6, 1)) == Decimal("1550.69")

    def test_agenzie_viaggio_fiavet_level4_salary_tranche2(self) -> None:
        """Level 4 second tranche (Sep 2026): 1680.69 EUR/month."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        lv = ccnl.level_by_code("4")
        assert lv.base_salary.value_at(date(2026, 9, 1)) == Decimal("1680.69")

    def test_agenzie_viaggio_fiavet_level_ordering(self) -> None:
        """QA is highest-order level; 7 is lowest-order level."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["QA"] == max(orders.values())
        assert orders["7"] == min(orders.values())

    def test_agenzie_viaggio_fiavet_additional_months(self) -> None:
        """Additional months: 14 (tredicesima + quattordicesima)."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            14
        )

    def test_agenzie_viaggio_fiavet_hourly_divisor(self) -> None:
        """Hourly divisor: 172 (Art. 146 CCNL Fiavet 2019)."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(172)

    def test_agenzie_viaggio_fiavet_no_fixed_allowances(self) -> None:
        """Conglobated model: all levels have no fixed allowances."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        for lv in ccnl.levels:
            assert lv.fixed_allowances == ()

    def test_agenzie_viaggio_fiavet_tax_sector(self) -> None:
        """Contract declares TERZIARIO tax sector."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        assert ccnl.meta.tax_sector == TaxSector.TERZIARIO

    def test_agenzie_viaggio_fiavet_seniority_cadence(self) -> None:
        """Seniority: triennale (36 months), maximum 6 scatti."""
        ccnl = load_ccnl("agenzie-viaggio-fiavet")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 36
        assert si.maximum_count == 6


class TestLoadTerziarioConfesercenti:
    """Tests for CCNL Terziario Distribuzione e Servizi — Confesercenti (H012)."""

    def test_terziario_confesercenti_loads(self) -> None:
        """Contract loads with correct id and CNEL code."""
        ccnl = load_ccnl("terziario-confesercenti")
        assert ccnl.meta.ccnl_id == "terziario-confesercenti"
        assert ccnl.meta.cnel_code == "H012"

    def test_terziario_confesercenti_has_8_levels(self) -> None:
        """Q, I-VII on the ordinary ladder; OV1, OV2 the operatori di vendita."""
        ccnl = load_ccnl("terziario-confesercenti")
        codes = {lv.code for lv in ccnl.levels if lv.ladder is None}
        assert codes == {"Q", "I", "II", "III", "IV", "V", "VI", "VII"}
        sales = {lv.code for lv in ccnl.levels if lv.ladder == "operatori_vendita"}
        assert sales == {"OV1", "OV2"}

    def test_terziario_confesercenti_level4_salary_tranche1(self) -> None:
        """Level IV first tranche (Apr 2023): paga base 1122.46 EUR/month."""
        ccnl = load_ccnl("terziario-confesercenti")
        lv = ccnl.level_by_code("IV")
        assert lv.base_salary.value_at(date(2023, 4, 1)) == Decimal("1122.46")

    def test_terziario_confesercenti_level4_salary_tranche5(self) -> None:
        """Level IV fifth tranche (Nov 2026): paga base 1292.46 EUR/month."""
        ccnl = load_ccnl("terziario-confesercenti")
        lv = ccnl.level_by_code("IV")
        assert lv.base_salary.value_at(date(2026, 11, 1)) == Decimal("1292.46")

    def test_terziario_confesercenti_level_ordering(self) -> None:
        """On the ordinary ladder Q has the highest order and VII the lowest."""
        ccnl = load_ccnl("terziario-confesercenti")
        orders = {lv.code: lv.order for lv in ccnl.levels if lv.ladder is None}
        assert orders["Q"] == max(orders.values())
        assert orders["VII"] == min(orders.values())

    def test_terziario_confesercenti_additional_months(self) -> None:
        """Additional months: 14 (tredicesima + quattordicesima)."""
        ccnl = load_ccnl("terziario-confesercenti")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            14
        )

    def test_terziario_confesercenti_hourly_divisor(self) -> None:
        """Hourly divisor: 168 (Art. 211 CCNL 2019, 40h/week)."""
        ccnl = load_ccnl("terziario-confesercenti")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(168)

    def test_terziario_confesercenti_elements(self) -> None:
        """Arts. 210, 219 and 222: contingenza, terzo elemento, cassa; two rows more."""
        ccnl = load_ccnl("terziario-confesercenti")
        for lv in (lv for lv in ccnl.levels if lv.ladder is None):
            contingenza, *further, terzo, cassa = lv.fixed_allowances
            assert contingenza.code == "CONTINGENZA_EDR"
            assert [a.code for a in further] == {
                "Q": ["IND_FUNZIONE"],
                "VII": ["ALTRI_ELEMENTI"],
            }.get(lv.code, [])
            assert terzo.code == "TERZO_ELEMENTO_NAZIONALE"
            assert terzo.replaced_by == "provincial_element"
            assert (cassa.code, cassa.role) == ("IND_CASSA", "cassiere")

    def test_terziario_confesercenti_tax_sector(self) -> None:
        """Contract declares TERZIARIO tax sector."""
        ccnl = load_ccnl("terziario-confesercenti")
        assert ccnl.meta.tax_sector == TaxSector.TERZIARIO

    def test_terziario_confesercenti_seniority_cadence(self) -> None:
        """Seniority: triennale (36 months), maximum 10 scatti."""
        ccnl = load_ccnl("terziario-confesercenti")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 36
        assert si.maximum_count == 10


class TestLoadTurismoFederalberghi:
    """Tests for CCNL Turismo — Federalberghi/Faita (H052)."""

    def test_turismo_federalberghi_loads(self) -> None:
        """Contract loads with correct id and CNEL code."""
        ccnl = load_ccnl("turismo-federalberghi")
        assert ccnl.meta.ccnl_id == "turismo-federalberghi"
        assert ccnl.meta.cnel_code == "H052"

    def test_turismo_federalberghi_has_10_levels(self) -> None:
        """Contract has exactly 10 levels: A, B, 1-6s, 6, 7."""
        ccnl = load_ccnl("turismo-federalberghi")
        codes = {lv.code for lv in ccnl.levels}
        assert len(ccnl.levels) == 10
        assert codes == {"A", "B", "1", "2", "3", "4", "5", "6s", "6", "7"}

    def test_turismo_federalberghi_level4_salary_tranche1(self) -> None:
        """Level 4 first tranche (lug 2024): 1620.69 EUR/month."""
        ccnl = load_ccnl("turismo-federalberghi")
        lv = ccnl.level_by_code("4")
        assert lv.base_salary.value_at(date(2024, 7, 1)) == Decimal("1620.69")

    def test_turismo_federalberghi_level4_salary_tranche3(self) -> None:
        """Level 4 third tranche (mag 2026): 1695.69 EUR/month."""
        ccnl = load_ccnl("turismo-federalberghi")
        lv = ccnl.level_by_code("4")
        assert lv.base_salary.value_at(date(2026, 5, 1)) == Decimal("1695.69")

    def test_turismo_federalberghi_level_ordering(self) -> None:
        """Level A is highest-order; level 7 is lowest-order."""
        ccnl = load_ccnl("turismo-federalberghi")
        orders = {lv.code: lv.order for lv in ccnl.levels}
        assert orders["A"] == max(orders.values())
        assert orders["7"] == min(orders.values())

    def test_turismo_federalberghi_additional_months(self) -> None:
        """Additional months: 14 (tredicesima + quattordicesima)."""
        ccnl = load_ccnl("turismo-federalberghi")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            14
        )

    def test_turismo_federalberghi_hourly_divisor(self) -> None:
        """Hourly divisor: 172 (Art. 151 CCNL 2010, 40h/week)."""
        ccnl = load_ccnl("turismo-federalberghi")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(172)

    def test_turismo_federalberghi_quadri_allowance_only(self) -> None:
        """Conglobated model: only the quadri A and B have an allowance (art. 145)."""
        ccnl = load_ccnl("turismo-federalberghi")
        for lv in ccnl.levels:
            codes = [a.code for a in lv.fixed_allowances]
            assert codes == (["IND_FUNZIONE_QUADRI"] if lv.code in {"A", "B"} else [])

    def test_turismo_federalberghi_tax_sector(self) -> None:
        """Contract declares TERZIARIO tax sector."""
        ccnl = load_ccnl("turismo-federalberghi")
        assert ccnl.meta.tax_sector == TaxSector.TERZIARIO

    def test_turismo_federalberghi_seniority_cadence(self) -> None:
        """Seniority: triennale (36 months), maximum 6 scatti."""
        ccnl = load_ccnl("turismo-federalberghi")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 36
        assert si.maximum_count == 6


class TestLoadFunzioniCentraliAran:
    """Tests for CCNL Comparto Funzioni Centrali 2022-2024 (S005)."""

    def test_funzioni_centrali_aran_loads(self) -> None:
        """Contract loads with correct id and CNEL code."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        assert ccnl.meta.ccnl_id == "funzioni-centrali-aran"
        assert ccnl.meta.cnel_code == "S005"

    def test_funzioni_centrali_aran_has_4_levels(self) -> None:
        """4 areas for every employer; the ENAC, ANSFISA, ANSV positions apart."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        codes = {lv.code for lv in ccnl.levels if not lv.subsectors}
        agencies = {lv.code for lv in ccnl.levels if lv.subsectors}
        assert len(agencies) == 6
        assert codes == {
            "OPERATORI",
            "ASSISTENTI",
            "FUNZIONARI",
            "ELEVATE_PROFESSIONALITA",
        }

    def test_funzioni_centrali_aran_funzionari_salary_tranche1(self) -> None:
        """FUNZIONARI from 1/11/2022 (new classification): 1958.49 EUR/month."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        lv = ccnl.level_by_code("FUNZIONARI")
        assert lv.base_salary.value_at(date(2022, 11, 1)) == Decimal("1958.49")

    def test_funzioni_centrali_aran_funzionari_salary_tranche2(self) -> None:
        """FUNZIONARI second tranche (1/1/2024): 2113.59 EUR/month."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        lv = ccnl.level_by_code("FUNZIONARI")
        assert lv.base_salary.value_at(date(2024, 1, 1)) == Decimal("2113.59")

    def test_funzioni_centrali_aran_level_ordering(self) -> None:
        """ELEVATE_PROFESSIONALITA is highest-order; OPERATORI is lowest-order."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        orders = {lv.code: lv.order for lv in ccnl.levels if not lv.subsectors}
        assert orders["ELEVATE_PROFESSIONALITA"] == max(orders.values())
        assert orders["OPERATORI"] == min(orders.values())

    def test_funzioni_centrali_aran_additional_months(self) -> None:
        """Additional months: 13 (tredicesima only)."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == Decimal(
            13
        )

    def test_funzioni_centrali_aran_hourly_divisor(self) -> None:
        """Hourly divisor: 156 (Art. 29 c.3, 36h/week)."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(156)

    def test_funzioni_centrali_aran_no_fixed_allowances(self) -> None:
        """Conglobated model: all levels have no fixed allowances."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        for lv in ccnl.levels:
            assert lv.fixed_allowances == ()

    def test_funzioni_centrali_aran_tax_sector(self) -> None:
        """Contract declares PUBBLICA_AMMINISTRAZIONE tax sector."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        assert ccnl.meta.tax_sector == TaxSector.PUBBLICA_AMMINISTRAZIONE

    def test_funzioni_centrali_aran_seniority_cadence(self) -> None:
        """Seniority: maximum_count=0 (differenziali non automatici, Art. 16)."""
        ccnl = load_ccnl("funzioni-centrali-aran")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 1
        assert si.maximum_count == 0


class TestLoadCalzaturieroAssocalzaturifici:
    """Tests for CCNL Calzature (Assocalzaturifici), renewal of 17 July 2024."""

    def test_calzaturiero_only_the_quadri_take_the_function_allowance(self) -> None:
        """Art. 112, p. 19: 41.31 a month to the qualifica di quadro, level 8."""
        ccnl = load_ccnl("calzaturiero-assocalzaturifici")
        for lv in ccnl.levels:
            found = [(a.code, a.role) for a in lv.fixed_allowances]
            expected = [("IND_FUNZIONE_QUADRO", "quadro")] if lv.code == "8" else []
            assert found == expected, lv.code
        eighth = next(lv for lv in ccnl.levels if lv.code == "8")
        allowance = eighth.fixed_allowances[0]
        assert allowance.monthly.value_at(date(2026, 9, 1)) == Decimal("41.31")
