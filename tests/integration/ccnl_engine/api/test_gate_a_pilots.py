"""Gate A of the pilot CCNLs: what keeps the base case from being payable.

The base case is a full-time permanent impiegato (operaio for the drivers of
the Logistica, who have no impiegati) hired on 1 January 2026,
middle level of the CCNL, every fact the engine asks for stated, computed as
a competence year in operational mode.  Four worker profiles cross the two
facts that decide the cross-cutting blockers:

- the 2025 employment income, 25,000 EUR (eligible to the renewal regime of
  L. 199/2025 art. 1 c. 7) or 40,000 EUR (excluded);
- the comune of residence, A005 (a 2026 delibera in force) or F205 (Milan,
  no 2026 delibera: the 2025 rates stay in force).

Each pilot passes Gate A when every profile is payable.  The expected
blockers are today's: a change that closes one updates this table, so the
progress of the plan shows in the diff.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Final

import pytest

from ccnl_engine import (
    CompetenceYearPlan,
    CompetenceYearResult,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.inputs import (
    AgriculturalZone,
    ContributableHours,
    CurrentYearTaxFacts,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    InailCoverage,
    IncomeEstimateQuality,
    NoPensionFund,
    PaidHolidayDays,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    TaxSector,
    WeeklyHours,
    WorkerCategory,
)

type Blocker = tuple[str, str, str]

_HIRED: Final = date(2026, 1, 1)
_ELIGIBLE: Final = Decimal(25000)
_EXCLUDED: Final = Decimal(40000)
_WITH_DELIBERA: Final = "A005"
_MILAN: Final = "F205"
#: The employer pays every contractual fund of the pilots (codes of other
#: CCNLs are ignored).
_FUNDS_PAID: Final = frozenset({
    "ebnt",
    "fast",
    "quas",
    "ebt",
    "fondo_est",
    "aster",
    "quadrifor",
    "ebm",
    "ebm_salute",
    "metasalute",
    "flexible_benefits",
    "cadiprof",
    "ebipro",
    "sanilog",
    "ebilog",
    "fasc",
    "ebit",
    "fontur",
    "ebna",
    "sanarti",
    "enfea_salute",
    "bilateralita_confapi",
    "asim",
    "onbsi",
    "asi_scuola",
})

#: Blockers of a worker eligible to the renewal regime: the increment paid
#: inside the minimo is not quantified (REVIEW A1).
_RENEWAL: Final[frozenset[Blocker]] = frozenset({
    (
        "calculation_issue",
        "rinnovo_substitute_tax",
        "renewal_increment_in_minimum_unquantified",
    ),
    (
        "missing_rule",
        "rinnovo_substitute_tax",
        "rinnovo_minimum_increment_unquantified",
    ),
})
#: Blocker of a resident of a comune whose 2026 row carries earlier rates
#: (REVIEW A2).
#: 4 October and 1 November 2026 fall on a Sunday: a CCNL whose clause is
#: not sourced (work_rules.sunday_holidays) may pay them, so they stay open;
#: a clause that leaves 4 October out takes the law, which pays no quota.
_SUNDAY_HOLIDAY: Final[frozenset[Blocker]] = frozenset({
    ("open_limitation", "sunday_holiday", "sunday_holiday_ccnl_clause"),
})
_SURTAX_SOURCE: Final[frozenset[Blocker]] = frozenset({
    ("rule_source_weak", "addizionale_comunale", "assumed")
})
#: Blockers of the same resident above the comune's exemption threshold.
_SURTAX_PRIOR_RATES: Final[frozenset[Blocker]] = frozenset({
    ("calculation_issue", "addizionale_comunale", "deferred_to_installments"),
    (
        "missing_rule",
        "addizionale_comunale",
        "municipal_surtax_prior_year_rates",
    ),
    ("calculation_issue", "addizionale_comunale", "prior_year_rates_applied"),
})


def _owed(ccnl_id: str, feature: str, limitation: str) -> Blocker:
    return ("open_limitation", feature, f"{ccnl_id}/{limitation}")


_FARM = "operai-agricoli-florovivaisti"
_FARM_OFFICE = "impiegati-tecnici-agricoli"
#: Blockers of each pilot that no fact of the base case clears.  A pilot that
#: is not complete in the completeness report is ``reviewed``, not
#: production, so operational mode does not pay it.
_SPECIFIC: Final[dict[str, frozenset[Blocker]]] = {
    "autoscuole-unasca": frozenset(),
    "aziende-termali-federterme": frozenset(),
    "chimica-farmaceutica-federchimica": frozenset(),
    "turismo-federalberghi": frozenset(),
    "turismo-federalberghi-alberghi-minori": frozenset(),
    "industria-turistica-federturismo": frozenset(),
    "pubblici-esercizi-fipe-angem": frozenset(),
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva": frozenset(),
    "terziario-confesercenti": frozenset(),
    "dmo-federdistribuzione": frozenset(),
    "metalmeccanico-confapi": frozenset(),
    "metalmeccanico-federmeccanica": frozenset(),
    "studi-professionali-confprofessioni": frozenset(),
    "pulizia-artigianato-confartigianato": frozenset(),
    "acconciatura-estetica-confartigianato": frozenset(),
    "comunicazione-artigianato-confartigianato": frozenset(),
    "chimica-affini-pmi-unionchimica": frozenset(),
    "informatica-pmi-unimatica": frozenset(),
    "multiservizi-cooperative-confapi": frozenset(),
    "scuole-materne-fism": frozenset(),
    "istituzioni-servizi-socio-assistenziali-anaste": frozenset(),
    "uneba-uneba": frozenset(),
    "commercio-confcommercio": frozenset(),
    "cooperative-sociali": frozenset(),
    "logistica-trasporto-confetra": frozenset(),
    "logistica-trasporto-confetra-viaggiante": frozenset(),
    "edilizia-ance": frozenset(),
    "edilizia-ance-impiegati": frozenset(),
    "edilizia-artigianato-cna": frozenset(),
    "edilizia-cooperative-ancpl": frozenset(),
    "edilizia-pmi-confapi-aniem": frozenset(),
    "metalmeccanico-artigianato": frozenset(),
    "legno-lapidei-artigianato-confartigianato": frozenset(),
    _FARM: frozenset(),
    _FARM_OFFICE: frozenset(),
    "portieri-fabbricati-confedilizia": frozenset(),
}
#: Pilots whose renewal increment cannot be measured at the middle level:
#: the CCNL does not list its renewal (``parameters.renewals``) or the
#: minimo before it.
_RENEWAL_UNMEASURED: Final[frozenset[str]] = frozenset()
#: Blockers of the same resident under the comune's exemption threshold: the
#: threshold comes from the earlier year's table, still assumed, so the zero
#: it gives is provisional as an amount computed on those rates would be.
_SURTAX_PRIOR_THRESHOLD: Final[frozenset[Blocker]] = frozenset({
    (
        "missing_rule",
        "addizionale_comunale",
        "municipal_surtax_prior_year_rates",
    ),
    ("calculation_issue", "addizionale_comunale", "prior_year_rates_applied"),
})
#: Pilots whose middle level stays under Milan's exemption threshold: the
#: comunale is a provisional zero.
_UNDER_MILAN_THRESHOLD: Final = frozenset({
    "autoscuole-unasca",
    "aziende-termali-federterme",
    "cooperative-sociali",
    _FARM_OFFICE,
    "istituzioni-servizi-socio-assistenziali-anaste",
    "turismo-federalberghi",
    "turismo-federalberghi-alberghi-minori",
    "industria-turistica-federturismo",
    "pubblici-esercizi-fipe-angem",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
    "studi-professionali-confprofessioni",
    "portieri-fabbricati-confedilizia",
    "pulizia-artigianato-confartigianato",
    "acconciatura-estetica-confartigianato",
    "metalmeccanico-artigianato",
    _FARM,
    "multiservizi-cooperative-confapi",
    "scuole-materne-fism",
    "uneba-uneba",
})
#: Pilots whose middle level drops under Milan's threshold once the renewal
#: increment is taxed at 5% and leaves the IRPEF base.
_UNDER_MILAN_THRESHOLD_TAXED: Final = frozenset({
    "comunicazione-artigianato-confartigianato",
    "informatica-pmi-unimatica",
    "terziario-confesercenti",
    "dmo-federdistribuzione",
    "commercio-confcommercio",
    "logistica-trasporto-confetra",
    "logistica-trasporto-confetra-viaggiante",
})
_PROFILES: Final = [
    (income, comune)
    for income in (_ELIGIBLE, _EXCLUDED)
    for comune in (_WITH_DELIBERA, _MILAN)
]


def _expected(ccnl_id: str, income: Decimal, comune: str) -> frozenset[Blocker]:
    expected = set(_SPECIFIC[ccnl_id])
    rules = load_ccnl(ccnl_id).work_rules
    if rules is None or rules.sunday_holidays is None:
        expected |= _SUNDAY_HOLIDAY
    if income == _ELIGIBLE and ccnl_id in _RENEWAL_UNMEASURED:
        expected |= _RENEWAL
    if comune == _MILAN:
        expected |= _SURTAX_SOURCE
        under = ccnl_id in _UNDER_MILAN_THRESHOLD or (
            income == _ELIGIBLE and ccnl_id in _UNDER_MILAN_THRESHOLD_TAXED
        )
        expected |= _SURTAX_PRIOR_THRESHOLD if under else _SURTAX_PRIOR_RATES
    return frozenset(expected)


@pytest.fixture(scope="module")
def engine() -> PayrollEngine:
    """Return the bundled engine in operational mode.

    Returns:
        The engine.
    """
    return PayrollEngine.bundled(mode="operational")


_CHIMICA = "chimica-farmaceutica-federchimica"
_TERME = "aziende-termali-federterme"
_STAFF = "logistica-trasporto-confetra"
_DRIVERS = "logistica-trasporto-confetra-viaggiante"
_PRINT = "comunicazione-artigianato-confartigianato"
#: INPS puts these firms in one sector or another: the employer states it.
_INPS_SECTOR: Final = {
    _TERME: TaxSector.TERZIARIO,
    _STAFF: TaxSector.TERZIARIO,
    _DRIVERS: TaxSector.INDUSTRIA,
    _PRINT: TaxSector.ARTIGIANATO,
}
_ANCE = "edilizia-ance-impiegati"
_SITE = "edilizia-ance"
_BUILDING: Final = frozenset({
    _ANCE,
    _SITE,
    "edilizia-artigianato-cna",
    "edilizia-cooperative-ancpl",
    "edilizia-pmi-confapi-aniem",
})
_CRAFT: Final = frozenset({
    "edilizia-artigianato-cna",
    "legno-lapidei-artigianato-confartigianato",
    "metalmeccanico-artigianato",
    "pulizia-artigianato-confartigianato",
    "acconciatura-estetica-confartigianato",
    _PRINT,
})


def _base_case(
    engine: PayrollEngine, ccnl_id: str, income: Decimal, comune: str
) -> CompetenceYearResult:
    levels = [lv for lv in engine.list_levels(ccnl_id) if lv.ladder is None]
    return engine.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=levels[len(levels) // 2].code,
                contract_type=Permanent(),
                category=(
                    WorkerCategory.OPERAIO
                    if ccnl_id in {_DRIVERS, _SITE, _FARM}
                    else WorkerCategory.IMPIEGATO
                ),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact(
                    months=0,
                    as_of=_HIRED,
                    source=SenioritySource.EMPLOYER_RECORDS,
                    apprenticeship_months=0,
                ),
                roles=frozenset(),
                sector=EmploymentSector.PRIVATE,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=True,
                # FIA Sanitario: enrolled without a written waiver.
                fund_opt_ins=(
                    frozenset({"fia_sanitario"}) if ccnl_id == _FARM_OFFICE else None
                ),
            ),
            employer=EmployerProfile(
                inail_rate=InailCoverage.NOT_APPLICABLE,
                headcount=Headcount(60),
                provincial_pay_element=False,
                # Chimica: the premio di partecipazione in place of the
                # elemento perequativo (renewal of 2015, p. 9).
                second_level_premium=True if ccnl_id == _CHIMICA else None,
                inps_sector=_INPS_SECTOR.get(ccnl_id),
                # Logistica: not a firm of the Sezione seconda (warehouses).
                legacy_section_applicable=(
                    False if ccnl_id in {_STAFF, _DRIVERS} else None
                ),
                contractual_funds=_FUNDS_PAID,
                permit_carryover=False,
                agricultural_zone=(
                    AgriculturalZone.ORDINARY
                    if ccnl_id in {_FARM, _FARM_OFFICE}
                    else None
                ),
                # A craft firm above fifteen employees: no CIGS of an indotto.
                cigs_indotto=False if ccnl_id in _CRAFT else None,
            ),
            prior_year=PriorYearTaxFacts(employment_income=income),
            current_year=CurrentYearTaxFacts(
                tax_year=2026,
                other_employment_income=Decimal(0),
                other_employment_inps_base=Decimal(0),
                other_income=Decimal(0),
                main_dwelling_income=Decimal(0),
                exempt_regime_income=Decimal(0),
                estimated_on=_HIRED,
                quality=IncomeEstimateQuality.DECLARED,
            ),
            default_facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore=comune,
                family_composition=FamilyComposition(),
                # Edilizia: the premio di produzione is of the province.
                work_province="IT-MI" if ccnl_id in _BUILDING else None,
                # The operai of the building sites are paid by the hour.
                ordinary_hours_worked=(
                    ContributableHours(Decimal(173)) if ccnl_id == _SITE else None
                ),
                presence_days=22 if ccnl_id == _SITE else None,
                paid_holiday_days=PaidHolidayDays(0) if ccnl_id == _SITE else None,
                earlier_ordinary_hours=(
                    (Decimal(173),) * 3 if ccnl_id == _SITE else None
                ),
            ),
        )
    )


@pytest.mark.parametrize("ccnl_id", sorted(_SPECIFIC))
@pytest.mark.parametrize(("income", "comune"), _PROFILES)
def test_base_case_blockers(
    engine: PayrollEngine, ccnl_id: str, income: Decimal, comune: str
) -> None:
    """The base case keeps exactly the blockers the plan still has to close."""
    year = _base_case(engine, ccnl_id, income, comune)
    blockers = {(b.code.value, b.feature or "", str(b.detail)) for b in year.blockers}
    expected = _expected(ccnl_id, income, comune)
    assert blockers == expected
    assert year.is_payable is (not expected)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "week", "full_time"),
    [
        ("lavoro-domestico-convivente", "CS", 54, WeeklyHours(Decimal(54))),
        ("lavoro-domestico-convivente-orario-ridotto", "BS", 30, None),
        ("lavoro-domestico-non-convivente", "BS", 30, None),
    ],
)
def test_a_household_pays_the_year_of_a_domestic_worker(
    engine: PayrollEngine,
    ccnl_id: str,
    level: str,
    week: int,
    full_time: WeeklyHours | None,
) -> None:
    """A household withholds no tax: its base case states hours, not a comune."""
    year = engine.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                weekly_hours=WeeklyHours(Decimal(week)),
                full_time_weekly_hours=full_time,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact(
                    months=0, as_of=_HIRED, source=SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            default_facts=PeriodFacts(
                contributable_hours=ContributableHours(Decimal(week) * 52 / 12)
            ),
        )
    )

    assert year.blockers == ()
    assert year.is_payable
