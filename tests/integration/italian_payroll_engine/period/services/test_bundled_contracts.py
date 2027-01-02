"""Every level of every bundled CCNL computes a regular run with sane totals.

A smoke check over the whole bundle, asserting invariants only: no expected
amount is frozen here, because values produced by the engine itself detect
no systematic error. Amounts are owned by the reference cases, the oracle
tests and the per-contract loader tests.

The same scan checks the minimum INPS base of every level
(:mod:`tests.knowledge.italian_payroll_engine.contribution.oracles`): a full month
of a full-time worker is contributed on at least 26 daily floors, unless
art. 7 c. 5 D.L. 463/1983 excludes the worker or a blocker on the INPS
amounts says the minimum is undetermined.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.agreement.facade import CCNL, TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    AgriculturalZone,
    ContributableHours,
    CurrentYearTaxFacts,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PublicEndOfService,
    WeeklyHours,
)
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.results import BlockerCode, CalculationStatus
from tests.integration.italian_payroll_engine.surtax.residence.builders import resident
from tests.knowledge.italian_payroll_engine.contribution.oracles import (
    AGRICULTURAL_OPERAIO_MONTHLY_FLOOR,
    FULL_TIME_MONTHLY_CONTRIBUTION_FLOOR,
    contribution_base,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import (
    new_hire,
    pricing_category,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Level

_ENGINE = PayrollEngine.bundled()
_SLUGS = [info.ccnl_id for info in PayrollEngine.bundled().list_contracts()]
#: Domestic contracts need declared weekly and contributable hours for INPS:
#: a full-time week, 54 hours for conviventi and 40 for non conviventi (the
#: weeks the bundle derives the monthly minimum from), the 30-hour ceiling
#: of the reduced-hours conviventi.
_DOMESTIC = {
    "lavoro-domestico-convivente": WeeklyHours(Decimal(54)),
    "lavoro-domestico-convivente-orario-ridotto": WeeklyHours(Decimal(30)),
    "lavoro-domestico-non-convivente": WeeklyHours(Decimal(40)),
}
_DOMESTIC_FACTS = PeriodFacts(contributable_hours=ContributableHours(Decimal(173)))
#: Ordinary hours of a full month of a worker paid by the hour.
_FULL_MONTH_HOURS = ContributableHours(Decimal(173))
_COMPUTED = frozenset({CalculationStatus.FINAL, CalculationStatus.PROVISIONAL})
#: Hired on 1 September with no other employment in 2026: the September run
#: is the first of the employment, so the zero opening state is the fact.
_HIRED = EmploymentPeriod(date(2026, 9, 1))
#: Work province of the CCNLs with provincial tables: Milano, Lodi and Monza.
_MILANO = "IT-MI"
#: First day of the oldest tax year the bundle computes.
_FIRST_TAX_DAY = date(2026, 1, 1)
_ONLY_EMPLOYMENT = CurrentYearTaxFacts.employment_only(2026, date(2026, 9, 1))
#: Issue of a run whose minimum INPS base the bundle cannot fix.
_MINIMUM_UNDETERMINED = "inps_minimum_base_undetermined"
#: Incomplete issues the scan accepts: the open minimum base, the
#: contractual fund contribution of a category the scan does not state, and
#: the choice of a fund the worker may waive (FIA), which it does not state.
_ACCEPTED = frozenset({
    _MINIMUM_UNDETERMINED,
    "contractual_fund_category_unknown",
    "contractual_fund_not_computed",
    "contractual_fund_hours_unknown",
    "fund_opt_ins_unknown",
})
_INPS = frozenset({"inps_employee", "inps_employer"})


def _minimum_held(result: PeriodResult, floor: Decimal) -> bool:
    """Whether the INPS base respects the minimum, or says it cannot.

    Returns:
        True for a base at or above ``floor`` to the whole euro (INPS circ.
        208/2001), or an undetermined minimum that blocks both INPS amounts.
    """
    (decision,) = (d for d in result.decisions if d.capability == "inps_employee")
    if any(i.code == _MINIMUM_UNDETERMINED for i in result.issues):
        causes = {BlockerCode.MISSING_FACT, BlockerCode.CALCULATION_ISSUE}
        return {b.feature for b in result.blockers if b.code in causes} >= _INPS
    base = decision.inputs["base"]
    return isinstance(base, Decimal) and base >= contribution_base(floor)


def _floor(ccnl: CCNL, category: WorkerCategory | None) -> Decimal:
    """Return the monthly minimum of a full-time worker of ``category``.

    Returns:
        26 times 51.70 for an operaio agricolo, 26 times 58.13 otherwise.
    """
    if (
        ccnl.meta.tax_sector is TaxSector.AGRICOLTURA
        and category is WorkerCategory.OPERAIO
    ):
        return AGRICULTURAL_OPERAIO_MONTHLY_FLOOR
    return FULL_TIME_MONTHLY_CONTRIBUTION_FLOOR


def _computed(result: PeriodResult) -> bool:
    """Whether the run computed, or only an accepted issue is open.

    Returns:
        True for a final or provisional result, or an incomplete one whose
        incomplete issues are all accepted (:data:`_ACCEPTED`).
    """
    if result.assurance.calculation in _COMPUTED:
        return True
    return all(
        i.code in _ACCEPTED
        for i in result.issues
        if i.status is CalculationStatus.INCOMPLETE
    )


def _public_regime(ccnl: CCNL) -> PublicEndOfService | None:
    """Return the regime of a public employee hired in 2026: the TFR at INPS.

    Returns:
        ``tfr_inps`` on a CCNL of the public administrations, else ``None``.
    """
    public = ccnl.meta.tax_sector is TaxSector.PUBBLICA_AMMINISTRAZIONE
    return PublicEndOfService.TFR_INPS if public else None


def _facts(slug: str, ccnl: CCNL) -> PeriodFacts:
    """Return the facts of the scan, in Milano for a CCNL with provincial tables.

    Returns:
        :func:`_contract_facts`, with the work province of Milano, whose
        table prices every element, and 20 days of presence for its daily
        allowances on a CCNL that declares a territorial family.
    """
    facts = _contract_facts(slug, ccnl)
    if ccnl.meta.territorial_family is None:
        return facts
    return replace(facts, work_province=_MILANO, presence_days=20)


def _open_category(
    ccnl: CCNL, category: WorkerCategory | None
) -> WorkerCategory | None:
    """Return the category the pay needs on a level that leaves it open.

    Returns:
        ``impiegato`` for a level without a category of a CCNL with a
        territorial family (level 7 of the ANCE impiegati, quadri or
        impiegati), whose table elements are restricted to categories, and
        of a CCNL whose extra months go by category (construction);
        ``None`` otherwise.
    """
    parameters = ccnl.parameters
    by_category = bool(parameters.additional_months_by_category)
    if category is not None or not (ccnl.meta.territorial_family or by_category):
        return None
    return WorkerCategory.IMPIEGATO


def _contract_facts(slug: str, ccnl: CCNL) -> PeriodFacts:
    """Return the facts of the scan: a full month of hours where they are paid.

    Returns:
        The hours of the domestic contracts; the resident facts with 173
        ordinary hours worked on a CCNL that pays by the hour; zero eligible
        holidays where an hourly holiday quota is defined; the days of the
        daily allowances, with no leave taken, where the CCNL has them.
    """
    if slug in _DOMESTIC:
        return _DOMESTIC_FACTS
    if ccnl.parameters.hourly_pay is not None:
        return replace(
            resident(),
            ordinary_hours_worked=_FULL_MONTH_HOURS,
            paid_holiday_days=(
                PaidHolidayDays(0)
                if ccnl.parameters.hourly_pay.holiday_hours is not None
                else None
            ),
        )
    if ccnl.parameters.daily_presence_allowances:
        return replace(
            resident(),
            presence_days=20,
            site_presence_days=0,
            allowance_eligible_days=0,
        )
    if ccnl.parameters.meal_benefit_daily is not None:
        return replace(resident(), meal_benefit_days=0)
    return resident()


def test_bundle_lists_contracts() -> None:
    """The parametrization below runs on the real bundle, not an empty list."""
    assert len(_SLUGS) > 100


def _run_day(valid_until: date | None) -> date:
    """Return the day of the run of a level.

    Returns:
        The hire day, or the first of the last month of a closed level.
    """
    if valid_until is None or _HIRED.started_on < valid_until:
        return _HIRED.started_on
    last_valid = valid_until - timedelta(days=1)
    return date(last_valid.year, last_valid.month, 1)


def _employer(ccnl: CCNL, subsectors: tuple[str, ...]) -> EmployerProfile:
    return EmployerProfile(
        inail_rate=Decimal(10),
        headcount=Headcount(50),
        provincial_pay_element=False,
        second_level_premium=False,
        cigs_indotto=False,
        cuaf_exemption=False,
        agricultural_zone=AgriculturalZone.ORDINARY,
        public_life_insurance=False if _public_regime(ccnl) else None,
        inps_sector=ccnl.meta.tax_sector,
        contractual_funds=frozenset(),
        solidarity_fund_covered=(
            True
            if ccnl.parameters.solidarity_fund is not None
            and ccnl.parameters.solidarity_fund.requires_employer_coverage
            else None
        ),
        subsector=subsectors[0] if subsectors else None,
    )


def _week(slug: str, level: Level) -> WeeklyHours | None:
    """Return the weekly hours a domestic run states, those of a flat level.

    Returns:
        ``None`` outside domestic work.
    """
    ceiling = level.flat_pay_max_weekly_hours
    return _DOMESTIC.get(slug) if ceiling is None else WeeklyHours(Decimal(ceiling))


def _sane(result: PeriodResult) -> bool:
    """Whether the run computed positive gross and net and a covering cost.

    Returns:
        ``True`` when every total is sane.
    """
    gross = result.period_gross
    return (
        _computed(result)
        and gross > 0
        and result.period_net > 0
        and result.contribution_breakdown.employee >= 0
        and result.period_employer_cost >= gross
    )


@pytest.mark.parametrize("slug", _SLUGS)
def test_every_level_computes_sane_totals(slug: str) -> None:
    """Gross and net are positive, contributions non-negative, cost covers gross.

    Net may exceed gross when tax credits such as the trattamento integrativo
    are paid, so only its sign is checked.  The INPS base holds the minimum
    of the sector or a blocker says it cannot be fixed.
    """
    failures: list[str] = []
    ccnl = load_ccnl(slug)
    increments = ccnl.parameters.seniority_increments
    for level in ccnl.levels:
        if level.valid_until is not None and level.valid_until <= _FIRST_TAX_DAY:
            continue  # abolished before the first tax year the bundle holds
        run_day = _run_day(level.valid_until)
        hired = _HIRED if run_day == _HIRED.started_on else EmploymentPeriod(run_day)
        category = pricing_category(increments, level.code) or _open_category(
            ccnl, level.category
        )
        week = _week(slug, level)
        result = _ENGINE.calculate_period(
            PeriodInput(
                run=PayrollRun.regular(year=run_day.year, month=run_day.month),
                payment_date=date(run_day.year, run_day.month, 27),
                employment=Employment(
                    ccnl_id=slug,
                    level_code=level.code,
                    weekly_hours=week,
                    full_time_weekly_hours=week,
                    seniority=new_hire(),
                    category=category,
                    employment_period=hired,
                    roles=frozenset(),
                    pension_fund=NoPensionFund(),
                    contract_type=Permanent(),
                    public_end_of_service=_public_regime(ccnl),
                ),
                employer=_employer(ccnl, level.subsectors),
                facts=_facts(slug, ccnl),
                current_year=(
                    _ONLY_EMPLOYMENT
                    if hired is _HIRED
                    else CurrentYearTaxFacts.employment_only(run_day.year, run_day)
                ),
            )
        )
        gross = result.period_gross
        held = slug in _DOMESTIC or _minimum_held(
            result, _floor(ccnl, category or level.category)
        )
        if not (held and _sane(result)):
            failures.append(
                f"{level.code}: status={result.assurance.calculation} gross={gross} "
                f"net={result.period_net} cost={result.period_employer_cost}"
            )
    assert failures == []
