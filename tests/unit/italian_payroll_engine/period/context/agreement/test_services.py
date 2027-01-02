"""Unit tests for the agreement, dates and rules selected for a run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, TypedDict

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.fpls.models import FplsDiscontinuousWorkers
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    HigherDuties,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.agreement.services import (
    RunContract,
    load_contract,
    with_employer_sector,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_LOGISTICA = load_ccnl("logistica-trasporto-confetra")
_METAL = load_ccnl("metalmeccanico-federmeccanica")


def test_a_single_sector_ccnl_needs_no_stated_sector() -> None:
    """A CCNL of one sector is read in it and leaves nothing open."""
    assert with_employer_sector(_METAL, None) == (_METAL, ())


def test_a_ccnl_of_several_sectors_leaves_them_open_when_none_is_stated() -> None:
    """Logistica reads the industria and names its three sectors as open."""
    ccnl, open_sectors = with_employer_sector(_LOGISTICA, None)

    assert ccnl is _LOGISTICA
    assert open_sectors == (
        TaxSector.ARTIGIANATO,
        TaxSector.INDUSTRIA,
        TaxSector.TERZIARIO,
    )


def test_the_stated_sector_replaces_the_sector_of_the_ccnl() -> None:
    """A spedizioniere is read in the terziario; nothing stays open."""
    ccnl, open_sectors = with_employer_sector(_LOGISTICA, TaxSector.TERZIARIO)

    assert ccnl.meta.tax_sector is TaxSector.TERZIARIO
    assert ccnl.levels == _LOGISTICA.levels
    assert open_sectors == ()


def test_the_sector_of_the_ccnl_keeps_the_ccnl() -> None:
    """Stating the sector the CCNL already reads changes nothing."""
    assert with_employer_sector(_LOGISTICA, TaxSector.INDUSTRIA) == (_LOGISTICA, ())
    assert with_employer_sector(_METAL, TaxSector.INDUSTRIA) == (_METAL, ())


@pytest.mark.parametrize(
    ("ccnl_id", "sector"),
    [
        ("commercio-confcommercio", TaxSector.INDUSTRIA),
        ("metalmeccanico-federmeccanica", TaxSector.TERZIARIO),
        ("acconciatura-estetica-confartigianato", TaxSector.TERZIARIO),
        ("pulizia-artigianato-confartigianato", TaxSector.INDUSTRIA),
    ],
)
def test_a_firm_states_the_sector_of_its_activity(
    ccnl_id: str, sector: TaxSector
) -> None:
    """Art. 49 L. 88/1989: the activity decides; outside the crafts no FSBA."""
    own = load_ccnl(ccnl_id)
    ccnl, open_sectors = with_employer_sector(own, sector)

    assert ccnl.meta.tax_sector is sector
    assert ccnl.parameters.solidarity_fund is None
    assert ccnl.levels == own.levels
    assert open_sectors == ()


@pytest.mark.parametrize(
    ("ccnl_id", "sector"),
    [
        ("logistica-trasporto-confetra", TaxSector.PUBBLICA_AMMINISTRAZIONE),
        # The CCNL holds no FSBA, which an artisan firm owes.
        ("metalmeccanico-federmeccanica", TaxSector.ARTIGIANATO),
        ("commercio-confcommercio", TaxSector.EDILIZIA),
        # A wage-integration fund of the activity itself.
        ("studi-professionali-confprofessioni", TaxSector.INDUSTRIA),
        # The building crafts are under the CIGO.
        ("edilizia-artigianato-cna", TaxSector.TERZIARIO),
        ("operai-agricoli-florovivaisti", TaxSector.INDUSTRIA),
    ],
)
def test_a_sector_the_employers_cannot_be_in_is_rejected(
    ccnl_id: str, sector: TaxSector
) -> None:
    """No caller can move a run to a sector the employers are not in."""
    with pytest.raises(InvalidInputError, match="inps_sector"):
        with_employer_sector(load_ccnl(ccnl_id), sector)


_REPO = bundled_repository()
_SICK = (SicknessEpisode("a", date(2026, 3, 4), date(2026, 3, 4)),)


def _contract(
    ccnl_id: str,
    level: str,
    month: tuple[int, int] = (2026, 3),
    paid: date = date(2026, 3, 18),
    **facts: object,
) -> RunContract:
    facts.setdefault("employer", EmployerProfile(headcount=Headcount(50)))
    facts.setdefault("opening_state", PeriodState.zero())
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=month[0], month=month[1]),
        payment_date=paid,
        ccnl_id=ccnl_id,
        level_code=level,
        **facts,  # type: ignore[arg-type]
    )
    return load_contract(request, _REPO)


def test_a_december_paid_late_takes_the_contributions_of_december() -> None:
    """INPS circ. 237/2016: contributions by competence, IRPEF by payment."""
    ctx = _contract(
        "commercio-confcommercio", "4", month=(2026, 12), paid=date(2027, 1, 15)
    )
    sector = ctx.ccnl.meta.tax_sector
    competence = _REPO.load_year_rules(2026, sector, 50)
    assert ctx.year_rules.year == 2027
    assert ctx.year_rules.inps_ruleset == competence.inps_ruleset
    assert ctx.year_rules.tfr_revaluation == competence.tfr_revaluation


def test_the_dates_of_a_run_and_the_unknowns_of_a_plain_one() -> None:
    """Nothing is asked of the employer when no rule waits for a fact."""
    ctx = _contract("commercio-confcommercio", "4")
    assert ctx.date_ctx.payment_date == date(2026, 3, 18)
    assert ctx.tctx.competence == date(2026, 3, 1)
    assert ctx.level.code == "4"
    assert ctx.sector_unknown == ()
    assert ctx.subsector_unknown is False
    assert ctx.territorial_gap is None


def test_a_level_the_agreement_does_not_hold_is_refused() -> None:
    """The level is asked before any pay is read."""
    with pytest.raises(UnknownLevelError) as refused:
        _contract("commercio-confcommercio", "none-such")
    assert refused.value.level_code == "none-such"
    assert refused.value.ccnl_id == "commercio-confcommercio"


@pytest.mark.parametrize(
    ("ccnl_id", "level", "employer", "message", "field", "feature"),
    [
        # Pelli Assopellettieri: level 1 ended with 2023.
        pytest.param(
            "pelli-cuoio-industria-assopellettieri",
            "1",
            EmployerProfile(headcount=Headcount(50)),
            "no longer valid",
            "Employment.level_code",
            "base_salary",
            id="expired-level",
        ),
        pytest.param(
            "commercio-confcommercio",
            "4",
            EmployerProfile(headcount=Headcount(50), options={"nope": "x"}),
            "of commercio-confcommercio",
            "EmployerProfile.options",
            "employer_facts",
            id="foreign-option",
        ),
        pytest.param(
            "commercio-confcommercio",
            "4",
            EmployerProfile(headcount=Headcount(50), sickness_window_counting=True),
            "alternative comporto window",
            "EmployerProfile.sickness_window_counting",
            "sickness",
            id="unoffered-comporto-window",
        ),
        pytest.param(
            "chimica-farmaceutica-federchimica",
            "E4",
            EmployerProfile(headcount=Headcount(50), subsector="abrasivi"),
            "not in the table",
            "Employment.level_code",
            "employer_facts",
            id="level-not-in-abrasivi-table",
        ),
    ],
)
def test_the_agreement_rejects_an_inapplicable_level_or_employer_choice(
    ccnl_id: str,
    level: str,
    employer: EmployerProfile,
    message: str,
    field: str,
    feature: str,
) -> None:
    """The agreement rejects expired or inapplicable rules on the relevant field."""
    with pytest.raises(InvalidInputError, match=message) as refused:
        _contract(ccnl_id, level, employer=employer)
    assert (refused.value.field, refused.value.feature) == (field, feature)


_FOOD = "alimentari-federalimentare"
_OIL_LEVELS = "['OL1', 'OL2', 'OL3', 'OL4', 'OL5', 'OL6', 'OL7', 'OL8', 'OL9', 'OL10']"


def _food(
    level: str, subsector: str | None, role: str | None, duty: str | None = None
) -> RunContract:
    return _contract(
        _FOOD,
        level,
        employer=EmployerProfile(headcount=Headcount(10), subsector=subsector),
        roles=None if role is None else frozenset({role}),
        higher_duties=()
        if duty is None
        else (HigherDuties(duty, date(2026, 3, 1), replaces_absent=False),),
    )


@pytest.mark.parametrize(
    ("level", "subsector", "role", "duty", "message"),
    [
        ("3", None, "oil_industry", None, "state EmployerProfile.subsector 'olio_mar"),
        ("3", "carni", "oil_industry", None, _OIL_LEVELS),
        ("3", "olio_margarina", "oil_industry", None, _OIL_LEVELS),
        ("3", "olio_margarina", None, None, _OIL_LEVELS),
        ("OL8", "olio_margarina", "oil_industry", "1S", "level '1S' of alimentari"),
        ("3", "carni", None, "OL1", "level 'OL1' of alimentari"),
        ("OL8", "olio_margarina", None, "OL7", "state the role 'oil_industry'"),
        ("5", None, "sugar_industry", None, "state EmployerProfile.subsector 'sacc"),
        ("6", "saccarifero", None, "5", "state the role 'sugar_industry'"),
    ],
)
def test_the_sections_of_the_food_industry_never_take_another_scale(
    level: str, subsector: str | None, role: str | None, duty: str | None, message: str
) -> None:
    """Role, sub-sector, level and higher level of one section go together."""
    with pytest.raises(InvalidInputError) as refused:
        _food(level, subsector, role, duty)
    assert message in str(refused.value)


def test_a_section_stated_whole_is_priced_with_its_rules() -> None:
    """An oil firm of 10 pays 13.35 months, a sugar one 226 hours in June."""
    oil = _food("OL8", "olio_margarina", "oil_industry", "OL7").ccnl.parameters
    sugar = _food("6", "saccarifero", "sugar_industry", "5").ccnl.parameters

    assert oil.additional_months.value_at(date(2026, 3, 1)) == Decimal("13.35")
    assert oil.fourteenth_hours is None
    assert sugar.additional_months.value_at(date(2026, 3, 1)) == Decimal(14)
    assert sugar.fourteenth_hours is not None
    assert sugar.fourteenth_hours.hours == Decimal(226)


def _reinsertion(level: str) -> RunContract:
    return _contract(
        "legno-lapidei-artigianato-confartigianato",
        level,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(entry_pay=True, entry_pay_clause="reinsertion"),
        employment_period=EmploymentPeriod(date(2023, 1, 1)),
        events=_SICK,
    )


def test_a_reinserted_worker_keeps_the_job_for_seventy_days_since_the_hire() -> None:
    """Wood 2018: the window is the whole contract, 40 months with this one."""
    rules = _reinsertion("D").ccnl.work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.max_duration_days == 70
    assert {w.window_months for w in rules.sickness_rules.comporto_windows} == {40}


def test_the_reinsertion_comporto_leaves_out_the_levels_of_the_clause() -> None:
    """Level F is not reinserted: the comporto of the CCNL holds."""
    rules = _reinsertion("F").ccnl.work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.max_duration_days != 70


def test_a_fixed_term_entry_keeps_the_job_for_the_days_of_its_clause() -> None:
    """Comunicazione art. 38 bis: 150 days over up to 24 months."""
    ctx = _contract(
        "comunicazione-artigianato-confartigianato",
        "4",
        contract_type=FixedTerm(term_ends_on=date(2026, 12, 31), entry_pay=True),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    rules = ctx.ccnl.work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    cumulation = rules.sickness_rules.cumulation
    days = (
        rules.sickness_rules.max_duration_days
        if cumulation is None
        else cumulation.fixed_term_comporto_days
    )
    assert days == 150


@pytest.mark.parametrize(
    ("category", "level"),
    [(WorkerCategory.IMPIEGATO, "5"), (WorkerCategory.OPERAIO, "6")],
)
def test_the_step_of_the_mechanics_waits_by_category(
    category: WorkerCategory, level: str
) -> None:
    """Art. 17: 12 months for an impiegato, 24 for an operaio; 15 are past."""
    ctx = _contract(
        "metalmeccanico-artigianato",
        "6",
        category=category,
        level_started_on=date(2024, 12, 1),
        employment_period=EmploymentPeriod(date(2024, 12, 1)),
    )
    assert ctx.level.code == level


def test_an_apprentice_takes_no_step_by_category() -> None:
    """Art. 17 moves the qualified workers alone."""
    ctx = _contract(
        "metalmeccanico-artigianato",
        "6",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(20),
        employment_period=EmploymentPeriod(date(2024, 7, 1)),
    )
    assert ctx.level.code == "6"


def test_an_apprentice_of_the_logistics_steps_by_the_months_of_training() -> None:
    """Art. 6: the 6J apprentices are level 6 after 24 months."""
    ctx = _contract("logistica-trasporto-confetra", "6J", contract_type=Apprentice(24))
    assert ctx.level.code == "6"


@pytest.mark.parametrize(("month", "level"), [(3, "1"), (4, "2")])
def test_a_role_passage_counts_its_months_from_the_start_of_the_level(
    month: int, level: str
) -> None:
    """Silk sampling: nine months from 2 June 2025 are whole from April."""
    ctx = _contract(
        "tessile-smi",
        "1",
        month=(2026, month),
        paid=date(2026, month, 18),
        roles=frozenset({"silk_sampling"}),
        level_started_on=date(2025, 6, 2),
        employment_period=EmploymentPeriod(date(2025, 6, 2)),
    )
    assert ctx.level.code == level


def test_the_hire_day_reads_a_table_that_starts_inside_the_month() -> None:
    """Tecnologi: the first minimo is of 25 February 2026, the day of the hire."""
    ctx = _contract(
        "universita-tecnologi-aran",
        "TECNOLOGO",
        month=(2026, 2),
        paid=date(2026, 2, 27),
        employment_period=EmploymentPeriod(date(2026, 2, 25)),
    )
    assert ctx.tctx.competence == date(2026, 2, 25)


def test_the_divisor_of_a_long_week_is_of_the_category() -> None:
    """Grafici editoriali: an impiegato on 36 hours is divided by 156."""
    ctx = _contract(
        "grafica-editoria-aieg",
        _REPO.load_ccnl("grafica-editoria-aieg").levels[3].code,
        category=WorkerCategory.IMPIEGATO,
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert ctx.ccnl.parameters.hourly_divisor.value_at(date(2026, 3, 1)) == 156


def test_a_fixed_term_of_the_cinemas_pays_the_discontinuity_rates() -> None:
    """IDIS: the reduced additional NASpI of the sector's own record."""
    ccnl = _REPO.load_ccnl("cinema-audiovisivi-industria")
    ctx = _contract(
        ccnl.meta.ccnl_id,
        ccnl.levels[1].code,
        contract_type=FixedTerm(term_ends_on=date(2026, 7, 31)),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    plain = _REPO.load_year_rules(2026, ccnl.meta.tax_sector, 50)
    assert plain.inps is not None
    assert plain.inps.fpls is not None
    regime = plain.inps.fpls.discontinuity
    assert regime is not None
    assert ctx.year_rules.fixed_term_additional_rate == (
        regime.fixed_term_additional_rate
    )


def test_a_public_law_employment_pays_no_naspi_of_the_public_fixed_terms() -> None:
    """The police are employed under public law."""
    ctx = _contract("forze-polizia-ordinamento-civile", "SOV_CAPO_4A")
    assert ctx.year_rules.inps is not None
    assert ctx.year_rules.inps.public_naspi is None


def test_a_porter_takes_the_rates_of_the_group_of_the_level() -> None:
    """meta.insured_groups: A1 is of the porters."""
    ctx = _contract("portieri-fabbricati-confedilizia", "A1")
    group = ctx.ccnl.meta.insured_group("A1")
    assert ctx.year_rules.inps is not None
    assert group is not None
    assert (
        ctx.year_rules.inps.insured_group == (ctx.year_rules.inps.insured_groups[group])
    )


def test_a_role_passage_counts_from_the_level_and_not_from_the_hire() -> None:
    """Hired in 2024, on silk sampling from June 2025: still level 1 in March."""
    ctx = _contract(
        "tessile-smi",
        "1",
        roles=frozenset({"silk_sampling"}),
        level_started_on=date(2025, 6, 2),
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    assert ctx.level.code == "1"


def test_an_apprentice_under_classified_keeps_the_level_of_the_track() -> None:
    """ASSIV: the 18 months of level 6 are of the workers, not of apprentices."""
    ctx = _contract(
        "vigilanza-privata-assiv",
        "6",
        contract_type=Apprentice(30),
        level_started_on=date(2024, 1, 1),
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    assert ctx.level.code == "6"


def test_a_postal_worker_is_insured_in_the_special_fund() -> None:
    """The former IPOST fund takes the place of the IVS of the sector."""
    ccnl = _REPO.load_ccnl("poste-italiane-k700")
    fund = ccnl.parameters.special_pension_fund
    assert fund is not None
    ctx = _contract(ccnl.meta.ccnl_id, ccnl.levels[2].code)
    assert ctx.year_rules.inps is not None
    assert ctx.year_rules.inps.employee_ivs_rate == fund.employee_ivs_rate


class _Amended(BundledKnowledgeRepository):
    """The bundled repository, with one CCNL amended by valid data."""

    def __init__(self, ccnl: CCNL) -> None:
        super().__init__()
        self._ccnl = ccnl

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the amended CCNL.

        Returns:
            The CCNL the repository was built with.
        """
        assert ccnl_id == self._ccnl.meta.ccnl_id
        return self._ccnl


def _fixed_term_of_the_cinemas(
    workers: FplsDiscontinuousWorkers, subsector: str | None = None
) -> RunContract:
    ccnl = _REPO.load_ccnl("cinema-audiovisivi-industria")
    parameters = ccnl.parameters.model_copy(update={"fpls_discontinuity": workers})
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50), subsector=subsector),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 18),
        ccnl_id=ccnl.meta.ccnl_id,
        level_code=ccnl.levels[1].code,
        category=WorkerCategory.OPERAIO,
        contract_type=FixedTerm(term_ends_on=date(2026, 7, 31)),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        opening_state=PeriodState.zero(),
    )
    return load_contract(
        request, _Amended(ccnl.model_copy(update={"parameters": parameters}))
    )


def _reduced_rate() -> Decimal:
    plain = _REPO.load_year_rules(2026, TaxSector.SPETTACOLO, 50)
    assert plain.inps is not None
    assert plain.inps.fpls is not None
    assert plain.inps.fpls.discontinuity is not None
    return plain.inps.fpls.discontinuity.fixed_term_additional_rate


def test_the_discontinuity_admits_a_category_the_agreement_names() -> None:
    """An operaio, where the CCNL admits the operai."""
    workers = FplsDiscontinuousWorkers(categories=frozenset({WorkerCategory.OPERAIO}))
    ctx = _fixed_term_of_the_cinemas(workers)
    assert ctx.year_rules.fixed_term_additional_rate == _reduced_rate()


def test_the_discontinuity_admits_a_subsector_the_agreement_names() -> None:
    """A distributor, where the CCNL admits distribution."""
    workers = FplsDiscontinuousWorkers(subsectors=frozenset({"distribuzione"}))
    ctx = _fixed_term_of_the_cinemas(workers, subsector="distribuzione")
    assert ctx.year_rules.fixed_term_additional_rate == _reduced_rate()


def test_a_role_passage_from_the_second_waits_for_the_next_month() -> None:
    """The passage is read on the first of the month: from 2 March, not yet."""
    ccnl = _REPO.load_ccnl("gomma-plastica-federazione-gomma-plastica")
    role = "produttore_prova"
    levels = tuple(
        level.model_copy(
            update={
                "role_transitions": tuple(
                    rule.model_copy(
                        update={
                            "role": role,
                            "from_day": date(2026, 3, 2),
                            "after_months": 1,
                        }
                    )
                    for rule in level.role_transitions
                )
            }
        )
        for level in ccnl.levels
    )
    held = next(level for level in levels if level.role_transitions)
    amended = _Amended(ccnl.model_copy(update={"levels": levels}))
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 18),
        ccnl_id=ccnl.meta.ccnl_id,
        level_code=held.code,
        roles=frozenset({role}),
        level_started_on=date(2025, 1, 1),
        opening_state=PeriodState.zero(),
    )
    assert load_contract(request, amended).level.code == held.code


def test_a_stated_sector_is_used_for_the_run() -> None:
    """A Logistica forwarder covered by terziario leaves no sector choice open."""
    ctx = _contract(
        "logistica-trasporto-confetra",
        "4",
        employer=EmployerProfile(
            headcount=Headcount(50), inps_sector=TaxSector.TERZIARIO
        ),
    )
    assert ctx.ccnl.meta.tax_sector is TaxSector.TERZIARIO
    assert ctx.sector_unknown == ()


def test_a_province_not_stated_leaves_a_territorial_gap() -> None:
    """The provincial construction table cannot be chosen without a work province."""
    ctx = _contract("edilizia-ance-impiegati", "4")
    assert ctx.territorial_gap == "work_province_unknown"


def test_an_omitted_subsector_leaves_the_choice_open() -> None:
    """Cinema has several overtime tables without a main subsector table."""
    ctx = _contract("cinema-audiovisivi-industria", "2")
    assert ctx.subsector_unknown is True


def test_the_level_category_sets_the_monthly_payments() -> None:
    """ANIEM art. 18: D1 is operaio; Edilcassa pays the Christmas bonus."""
    ctx = _contract("edilizia-pmi-confapi-aniem", "D1")
    assert ctx.ccnl.parameters.additional_months.value_at(date(2026, 3, 1)) == 12


class _SicknessFacts(TypedDict, total=False):
    """Request facts that select a non-default sickness schedule."""

    category: WorkerCategory
    contract_type: Apprentice
    employer: EmployerProfile
    roles: frozenset[str]


@pytest.mark.parametrize(
    ("ccnl_id", "level", "facts", "table"),
    [
        pytest.param(
            "calzaturiero-assocalzaturifici",
            "4",
            {"category": WorkerCategory.OPERAIO},
            "operaio",
            id="category",
        ),
        pytest.param(
            "calzaturiero-assocalzaturifici",
            "4",
            {"roles": frozenset({"intermedio"})},
            "role",
            id="intermedio",
        ),
        pytest.param(
            "commercio-confcommercio",
            "4",
            {"contract_type": Apprentice(6)},
            "apprentice",
            id="apprentice",
        ),
        pytest.param(
            "commercio-confcommercio",
            "OV1",
            {},
            "level",
            id="sales-operator",
        ),
        pytest.param(
            "logistica-trasporto-confetra",
            "4",
            {
                "employer": EmployerProfile(
                    headcount=Headcount(50), legacy_section_applicable=True
                )
            },
            "legacy",
            id="legacy-section",
        ),
    ],
)
def test_sickness_uses_the_rule_for_the_worker_or_employer(
    ccnl_id: str, level: str, facts: _SicknessFacts, table: str
) -> None:
    """Use the named sickness schedule, rather than the general one."""
    source = _REPO.load_ccnl(ccnl_id).work_rules
    assert source is not None
    expected: SicknessRules | None
    if table == "operaio":
        expected = source.sickness_rules_by_category[WorkerCategory.OPERAIO]
    elif table == "role":
        expected = source.sickness_rules_by_role["intermedio"]
    elif table == "apprentice":
        expected = source.apprentice_sickness_rules
    elif table == "level":
        expected = source.sickness_rules_by_level[level]
    else:
        expected = source.legacy_section_sickness_rules
    assert expected is not None
    expected = expected.in_force(date(2026, 3, 31))

    work = _contract(ccnl_id, level, events=_SICK, **facts).ccnl.work_rules

    assert work is not None
    assert work.sickness_rules == expected


def test_the_overtime_band_of_the_role_follows_the_category() -> None:
    """Abrasivi: the operaio's top pluriweekly band starts after 48 hours."""
    ctx = _contract(
        "chimica-farmaceutica-federchimica",
        "D1",
        employer=EmployerProfile(headcount=Headcount(50), subsector="abrasivi"),
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"orario_pluriperiodale"}),
    )
    work = ctx.ccnl.work_rules
    assert work is not None
    assert work.time_supplements is not None
    codes = {band.code for band in work.time_supplements.overtime_bands}
    assert "OT_ABR_PLURI_48" in codes
    assert "OT_ABR_PLURI_44" not in codes


def _farm_fixed_term() -> RunContract:
    return _contract(
        "operai-agricoli-florovivaisti",
        "Area2",
        category=WorkerCategory.OPERAIO,
        contract_type=FixedTerm(term_ends_on=date(2026, 9, 30)),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


def test_an_agricultural_fixed_term_has_twelve_monthly_payments() -> None:
    """Arts. 50, 52 and 53: the third element replaces both extra months."""
    ctx = _farm_fixed_term()
    assert ctx.ccnl.parameters.additional_months.value_at(date(2026, 3, 1)) == 12


def test_an_agricultural_fixed_term_accrues_tfr_at_its_contract_rate() -> None:
    """Art. 58: 8.63% of ordinary pay, so the divisor is 1 / 0.0863."""
    ctx = _farm_fixed_term()
    assert ctx.year_rules.tfr.accrual_divisor == 1 / Decimal("0.0863")


def test_stone_working_takes_cigo_instead_of_the_artisan_fund() -> None:
    """INPS circ. 76/2022: 3.30% CIGO plus 0.60% employer CIGS above 15."""
    ctx = _contract(
        "legno-lapidei-artigianato-confartigianato",
        "7",
        employer=EmployerProfile(
            headcount=Headcount(20),
            subsector="lapidei",
            activity=EmployerActivity.STONE_WORKING,
        ),
    )
    assert ctx.ccnl.parameters.solidarity_fund is None
    assert ctx.year_rules.inps is not None
    assert ctx.year_rules.inps.wage_integration_employer_rate == Decimal("0.039")


@pytest.mark.parametrize(
    ("contract_type", "rate"),
    [
        (Permanent(), Decimal("0.0083333333")),
        (FixedTerm(term_ends_on=date(2026, 9, 30)), Decimal(0)),
    ],
)
def test_the_tertiary_telecom_fund_replaces_fis_only_for_permanent_workers(
    contract_type: Permanent | FixedTerm, rate: Decimal
) -> None:
    """The employer share is two thirds of 1.25%, zero for a fixed term."""
    ctx = _contract(
        "telecomunicazioni-asstel",
        "C1",
        employer=EmployerProfile(
            headcount=Headcount(50), inps_sector=TaxSector.TERZIARIO
        ),
        contract_type=contract_type,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert ctx.year_rules.inps is not None
    assert ctx.year_rules.inps.wage_integration_employer_rate == rate


@pytest.mark.parametrize(("hours", "level"), [(0, "C4"), (8, "C4_PRIMO_IMPIEGO")])
def test_the_porter_entry_level_waits_for_twelve_months_of_effective_service(
    hours: int, level: str
) -> None:
    """Eight unpaid hours (one day) move the end from 31 March to 1 April."""
    opening = PeriodState.zero()
    if hours:
        opening = replace(
            opening,
            accrual=replace(
                opening.accrual,
                entry_absence_hours=((date(2026, 2, 4), Decimal(hours)),),
            ),
        )
    ctx = _contract(
        "portieri-fabbricati-confedilizia",
        "C4_PRIMO_IMPIEGO",
        employment_period=EmploymentPeriod(date(2025, 3, 31)),
        opening_state=opening,
    )
    assert ctx.level.code == level


def test_unconfirmed_company_agreements_leave_pay_elements_open() -> None:
    """Alimentari's allowance in lieu of company bargaining needs confirmation."""
    ctx = _contract("alimentari-federalimentare", "6")
    assert ctx.premium_unknown == ("MANCATA_CONTRATTAZIONE",)


def test_a_hire_cohort_prices_the_class_reached_in_the_competence_month() -> None:
    """ANIA table 2/B: L7 enters its fifth year at 48 months, paid 3001.64."""
    ctx = _contract(
        "assicurazioni-ania",
        "L7",
        employment_period=EmploymentPeriod(date(2022, 3, 1)),
        seniority=SeniorityFact(
            months=47,
            as_of=date(2026, 2, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
        ),
    )
    assert ctx.level.base_salary.value_at(date(2026, 3, 1)) == Decimal("3001.64")
