"""Unit tests for the INPS sector the employer states for a CCNL."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
    Permanent,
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
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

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
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=month[0], month=month[1]),
        payment_date=paid,
        ccnl_id=ccnl_id,
        level_code=level,
        opening_state=PeriodState.zero(),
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
    assert ctx.sector_unknown == ()
    assert ctx.subsector_unknown is False


def test_a_level_the_agreement_does_not_hold_is_refused() -> None:
    """The level is asked before any pay is read."""
    with pytest.raises(UnknownLevelError):
        _contract("commercio-confcommercio", "none-such")


def test_an_expired_level_is_refused_on_the_field_of_the_level() -> None:
    """Pelli Assopellettieri: level 1 ended with 2023."""
    with pytest.raises(InvalidInputError, match="no longer valid") as refused:
        _contract("pelli-cuoio-industria-assopellettieri", "1")
    assert (refused.value.field, refused.value.feature) == (
        "Employment.level_code",
        "base_salary",
    )


def test_an_option_of_another_agreement_is_refused_by_name() -> None:
    """The message names the CCNL whose options do not hold it."""
    employer = EmployerProfile(headcount=Headcount(50), options={"nope": "x"})
    with pytest.raises(InvalidInputError, match="of commercio-confcommercio"):
        _contract("commercio-confcommercio", "4", employer=employer)


def test_a_window_counting_the_agreement_does_not_offer_is_refused() -> None:
    """The employer's choice reaches the comporto of the CCNL."""
    employer = EmployerProfile(headcount=Headcount(50), sickness_window_counting=True)
    with pytest.raises(InvalidInputError, match="alternative comporto window"):
        _contract("commercio-confcommercio", "4", employer=employer)


def test_a_sickness_role_takes_its_own_rules() -> None:
    """Calzaturiero: the intermedi have theirs."""
    base = _REPO.load_ccnl("calzaturiero-assocalzaturifici")
    assert base.work_rules is not None
    ctx = _contract(
        base.meta.ccnl_id,
        base.levels[len(base.levels) // 2].code,
        roles=frozenset({"intermedio"}),
    )
    assert ctx.ccnl.work_rules is not None
    assert (
        ctx.ccnl.work_rules.sickness_rules
        == (base.work_rules.sickness_rules_by_role["intermedio"])
    )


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
