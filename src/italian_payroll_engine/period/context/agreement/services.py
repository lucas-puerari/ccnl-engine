"""CCNL and run rules: payment-year tax, competence-year INPS."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.cohort.rules import with_cohorts
from italian_payroll_engine.catalog.level.rules import level_in_force
from italian_payroll_engine.catalog.services import resolve_ccnl
from italian_payroll_engine.compensation.category_months.rules import (
    with_category_months,
)
from italian_payroll_engine.compensation.entry.absences.rules import known_absences
from italian_payroll_engine.compensation.entry.role.rules import with_role_transitions
from italian_payroll_engine.compensation.entry.step.rules import category_step
from italian_payroll_engine.compensation.entry.term.comporto.rules import (
    with_permanent_comporto,
    with_term_comporto,
)
from italian_payroll_engine.compensation.entry.transition.rules import (
    require_effective_salary,
)
from italian_payroll_engine.compensation.fixed_term.rules import with_fixed_term_tfr
from italian_payroll_engine.compensation.payment_day.rules import with_pay_day
from italian_payroll_engine.contribution.cigo.activity.rules import (
    cigo_activity,
    with_activity_cigo,
)
from italian_payroll_engine.contribution.fpls.rules import with_fpls_discontinuity
from italian_payroll_engine.contribution.insured_group.models import with_insured_group
from italian_payroll_engine.contribution.rate.rules import with_employer_facts
from italian_payroll_engine.contribution.special_fund.models import with_special_fund
from italian_payroll_engine.employer.option.rules import check_options
from italian_payroll_engine.employment.context.models import (
    EffectiveDateContext,
    TemporalContext,
)
from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.fund.solidarity.coverage.rules import (
    fund_covers,
    outside_cigo,
)
from italian_payroll_engine.fund.solidarity.models import (
    select_solidarity_fund,
    with_solidarity_headcount,
    with_solidarity_tiers,
)
from italian_payroll_engine.period.context.agreement.elements.services import (
    with_pay_elements,
)
from italian_payroll_engine.period.context.agreement.hire_day.rules import (
    from_the_hire_day,
)
from italian_payroll_engine.period.context.agreement.sector.services import (
    with_employer_sector,
)
from italian_payroll_engine.period.context.agreement.week.services import (
    with_role_hours,
    with_worker_week,
)
from italian_payroll_engine.period.context.agreement.worker.rules import with_worker_pay
from italian_payroll_engine.seniority.maturation.rules import with_legacy_cycle
from italian_payroll_engine.sickness.counting.rules import with_window_counting
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant import rules as sickness_variant
from italian_payroll_engine.working_time.subsector.rules import (
    check_level,
    with_subsector,
)
from italian_payroll_engine.working_time.subsector.validators import (
    check_section_role,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL, TaxSector
    from italian_payroll_engine.capability.registry.models import CapabilityCatalog
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.run.types import PeriodId
    from italian_payroll_engine.sector.models import YearRules
    from italian_payroll_engine.territorial.rules import TerritorialGap

__all__ = [
    "RunContract",
    "load_contract",
    "with_competence_contributions",
    "with_employer_sector",
]

#: Fields of :class:`YearRules` that follow competence: the INPS
#: contributions and the TFR revaluation at 31 December of the year.
_CONTRIBUTION_FIELDS = (
    "inps_ruleset",
    "inps",
    "apprentice",
    "domestic_contributions",
    "fixed_term_additional_rate",
    "fixed_term_renewal_increment",
    "fixed_term_exempt_categories",
    "fixed_term_additional_rate_provenance",
    "inps_sources",
    "inps_extraction",
    "tfr_revaluation",
)


@dataclass(frozen=True)
class RunContract:
    """CCNL, level, dates and yearly rules of a run.

    The ``*_unknown`` fields wait for a fact of the employer, ``option_unstated``
    for an option not stated; the ``territorial_*`` ones mark a provincial table not
    applied, ``by_category`` the CCNL of each category a premium may ask for.
    """

    ccnl: CCNL
    level: Level
    tctx: TemporalContext
    date_ctx: EffectiveDateContext
    year_rules: YearRules
    catalog: CapabilityCatalog
    provincial_unknown: tuple[str, ...] = ()
    sector_unknown: tuple[TaxSector, ...] = ()
    premium_unknown: tuple[str, ...] = ()
    subsector_unknown: bool = False
    territorial_gap: TerritorialGap | None = None
    territorial_unpriced: tuple[str, ...] = ()
    option_unstated: tuple[tuple[str, str], ...] = ()
    by_category: tuple[tuple[WorkerCategory, CCNL], ...] = ()
    individual_decisions: tuple[CalculationDecision, ...] | None = None


def _category(ccnl: CCNL, request: PeriodCalculationRequest) -> WorkerCategory | None:
    """Return the category of the worker: stated, else fixed by the level.

    Returns:
        The category, ``None`` when neither states one or no level matches.
    """
    if request.category is not None:
        return request.category
    level = next((lv for lv in ccnl.levels if lv.code == request.level_code), None)
    return None if level is None else level.category


def _with_entry_comporto(
    ccnl: CCNL, request: PeriodCalculationRequest, period_id: PeriodId
) -> CCNL:
    """Apply the entry comporto only when the run contains sickness.

    Returns:
        The unchanged agreement for a healthy month, or the selected clause.
    """
    ccnl = with_term_comporto(
        with_cohorts(ccnl, request, period_id), request.contract_type
    )
    if any(isinstance(event, SicknessEpisode) for event in request.events):
        ccnl = with_permanent_comporto(
            ccnl,
            request.contract_type,
            request.employment_period.started_on if request.employment_period else None,
            date(period_id.year, period_id.month, 1),
            request.level_code,
        )
    return ccnl


def _with_sector(ccnl: CCNL, request: PeriodCalculationRequest) -> tuple[CCNL, bool]:
    """Return the CCNL with the rules of the sub-sector of the employer.

    Returns:
        The CCNL, and whether its sub-sector has to be stated.
    """
    employer = request.employer
    duties = bool(request.higher_duties)
    check_section_role(ccnl, employer.subsector, request.roles, higher_duties=duties)
    for duty in request.higher_duties:
        check_level(ccnl, employer.subsector, duty.level_code)
    return with_subsector(
        ccnl,
        employer.subsector,
        _category(ccnl, request),
        level_code=request.level_code,
        headcount=employer.headcount.value,
    )


def load_contract(
    request: PeriodCalculationRequest, repo: KnowledgeRepository
) -> RunContract:
    """Load the CCNL, level and yearly rules of the run.

    Returns:
        The contract of the run.

    Raises:
        UnknownLevelError: When the CCNL has no level ``request.level_code``.
        InvalidInputError: On an expired level or an option of another CCNL.
    """
    period_id = request.period_id
    base = resolve_ccnl(repo, request.ccnl_id)
    ccnl = with_worker_week(base, request, _category(base, request))
    check_options(ccnl.meta.ccnl_id, ccnl.parameters.employer_options, request.employer)
    ccnl, sector_unknown = with_employer_sector(ccnl, request.employer.inps_sector)
    ccnl = with_window_counting(
        sickness_variant.with_sickness_in_force(
            ccnl, period_id, request.employer.legacy_section_applicable
        ),
        request.employer.sickness_window_counting,
    )
    ccnl, subsector_unknown = _with_sector(ccnl, request)
    ccnl = sickness_variant.with_sickness_variant(
        with_role_hours(ccnl, request, _category(ccnl, request)),
        _category(ccnl, request),
        request.contract_type,
        request.level_code,
        request.roles,
    )
    ccnl = with_category_months(ccnl, _category(ccnl, request))
    ccnl = _with_entry_comporto(ccnl, request, period_id)
    ccnl = with_role_transitions(
        with_worker_pay(ccnl, request, _category(ccnl, request)),
        request,
        date(period_id.year, period_id.month, 1),
    )
    try:
        selected_level = ccnl.level_by_code(request.level_code)
    except ValueError:
        raise UnknownLevelError(request.level_code, ccnl.meta.ccnl_id) from None
    tctx = with_pay_day(
        from_the_hire_day(
            TemporalContext.from_period(
                period_id.year, period_id.month, request.payment_date
            ),
            selected_level,
            request.employment_period,
        ),
        ccnl,
        request.run,
        request.employment_period,
    )
    if not level_in_force(selected_level, tctx.competence):
        msg = (
            f"level {selected_level.code!r} is no longer valid on {tctx.competence}; "
            "the worker's level must be restated"
        )
        raise InvalidInputError(
            msg, field="Employment.level_code", feature="base_salary"
        )
    family = ccnl.meta.territorial_family
    elements = with_pay_elements(
        ccnl,
        request,
        tctx.pay,
        () if family is None else repo.load_territorial_tables(family),
        _category(ccnl, request),
    )
    ccnl = with_legacy_cycle(
        category_step(elements.ccnl, _category(ccnl, request), request.contract_type),
        request.employer.legacy_section_applicable,
    )
    ccnl = select_solidarity_fund(ccnl, tctx.competence)
    activity = cigo_activity(ccnl, request.employer.activity)
    ccnl = outside_cigo(ccnl, activity)
    ccnl = with_solidarity_headcount(ccnl, request.employer.headcount.value)
    level = ccnl.level_by_code(request.level_code)
    level = require_effective_salary(
        ccnl,
        level,
        request.contract_type,
        tctx.competence,
        request.level_started_on,
        hired_on=(
            request.employment_period.started_on if request.employment_period else None
        ),
        seniority=request.seniority,
        absent=known_absences(request, ccnl, level),
    )
    date_ctx = EffectiveDateContext.from_period(
        period_id.year, period_id.month, tctx.payment
    )
    sector, headcount = ccnl.meta.tax_sector, request.employer.headcount.value
    year_rules = with_solidarity_tiers(
        with_competence_contributions(
            repo,
            repo.load_year_rules(tctx.fiscal_year, sector, headcount),
            period_id.year,
            sector,
            headcount,
        ),
        ccnl.parameters.solidarity_fund,
        headcount,
        covered=fund_covers(ccnl.parameters.solidarity_fund, request),
    )
    year_rules = with_activity_cigo(year_rules, sector, activity, headcount)
    year_rules = with_fixed_term_tfr(
        year_rules,
        ccnl,
        _category(ccnl, request),
        request.contract_type,
        tctx.competence,
    )
    if year_rules.inps is not None:
        inps = with_insured_group(
            year_rules.inps.for_public_fund(
                ccnl.meta.public_pension_fund,
                public_law_employment=ccnl.meta.public_law_employment,
            ),
            ccnl.meta.insured_group(level.code),
        )
        year_rules = with_employer_facts(
            year_rules.model_copy(update={"inps": inps}), request.employer
        )
    year_rules = with_special_fund(year_rules, ccnl.parameters.special_pension_fund)
    year_rules = with_fpls_discontinuity(
        year_rules,
        ccnl.parameters.fpls_discontinuity,
        _category(ccnl, request),
        request.employer.subsector,
        request.contract_type,
    )
    catalog = repo.load_capability_catalog(tctx.fiscal_year)
    return RunContract(
        ccnl,
        level,
        tctx,
        date_ctx,
        year_rules,
        catalog,
        elements.provincial_unknown,
        sector_unknown,
        elements.premium_unknown,
        subsector_unknown,
        elements.territorial_gap,
        elements.territorial_unpriced,
        elements.option_unstated,
        individual_decisions=elements.individual_decisions,
    )


def with_competence_contributions(
    repo: KnowledgeRepository,
    rules: YearRules,
    competence_year: int,
    sector: TaxSector,
    headcount: int,
) -> YearRules:
    """Return ``rules`` with the INPS and TFR revaluation rules of competence.

    INPS contributions follow competence: a December paid on 13 January is
    contributed in the December denuncia, at the rates and under the
    massimale of its own year (INPS circ. 237/2016 par. 2.1 and 3.1).  The
    TFR revaluation is that of 31 December of the competence year (art.
    2120 c. 4 c.c.).  The IRPEF rules stay those of the tax year of the
    payment.

    Returns:
        ``rules`` when they are of ``competence_year``; otherwise a copy
        whose contribution fields come from the rules of that year.  A
        competence year without bundled rules raises
        :class:`~italian_payroll_engine.errors.UnsupportedTaxYearError`.
    """
    if rules.year == competence_year:
        return rules
    source = repo.load_year_rules(competence_year, sector, headcount)
    return rules.model_copy(
        update={name: getattr(source, name) for name in _CONTRIBUTION_FIELDS}
    )
