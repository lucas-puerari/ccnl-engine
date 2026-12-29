"""Full payroll runs for the Federmeccanica text cases, level C3 by default."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    EmploymentSector,
    FixedTerm,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    PersonalWithholding,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount

if TYPE_CHECKING:
    from italian_payroll_engine.events import SicknessEpisode, WorkEvent
    from italian_payroll_engine.inputs import IndividualElement
    from italian_payroll_engine.leave.balance.models import LeaveBalance

#: The categories whose statutory pay in sickness differs.
OPERAIO = WorkerCategory.OPERAIO
IMPIEGATO = WorkerCategory.IMPIEGATO


def run(
    month: int,
    *events: WorkEvent,
    category: WorkerCategory = OPERAIO,
    hired: date = date(2024, 1, 1),
    probation_until: date | None = None,
    ended: date | None = None,
    ended_by: TerminationCause = TerminationCause.DISMISSAL,
    apprentice: Apprentice | None = None,
    fixed_term: FixedTerm | None = None,
    earlier: tuple[SicknessEpisode, ...] = (),
    week: tuple[int, int] | None = None,
    thirteenth: bool = False,
    roles: frozenset[str] | None = None,
    level: str = "C3",
    year: int = 2026,
    leave: tuple[LeaveBalance, ...] = (),
    fund: PensionFundEnrolment | None = None,
    company_premium: bool | None = None,
    subsector: str | None = None,
    qualifying_shifts: bool | None = None,
    seniority: SeniorityFact | None = None,
    withholdings: tuple[PersonalWithholding, ...] = (),
    income: Decimal | None = None,
    dues_from: date | None = None,
    dues: Decimal | None = None,
    elements: tuple[IndividualElement, ...] = (),
    funds: frozenset[str] | None = None,
    funds_paid: frozenset[str] | None = None,
    just_cause: bool = False,
    legacy_element: bool | None = None,
    ccnl: str = "metalmeccanico-federmeccanica",
) -> PeriodResult:
    """Calculate a run of a firm of 60 employees, of 2026 unless ``year`` says.

    ``week`` is the weekly hours of the worker and of the full time,
    ``income`` the employment income of the year before, ``dues_from``
    the first month of a union delegation and ``dues`` its amount,
    ``elements`` the pay above the minimo, ``funds`` the funds the employer
    names, ``funds_paid`` those already paid this year, ``just_cause`` that
    of the end, ``legacy_element`` whether an element of the past is kept and
    ``ccnl`` the CCNL.

    Returns:
        The payroll result with the events, after the ``earlier`` sickness
        episodes and with the ``leave`` balances, no other hourly
        element in their value.
    """
    zero = PeriodState.zero()
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.thirteenth(year, month)
            if thirteenth
            else PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=apprentice or fixed_term or Permanent(),
                category=category,
                roles=roles,
                qualifying_shifts=qualifying_shifts,
                legacy_pay_element=legacy_element,
                employment_period=EmploymentPeriod(
                    hired,
                    ended,
                    ended_by if ended else None,
                    just_cause=None
                    if ended is None or ended_by is TerminationCause.DEATH
                    else just_cause,
                    probation_until=probation_until,
                ),
                seniority=seniority
                or SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=fund or NoPensionFund(),
                tfr_treasury_fund=False,
                personal_withholdings=withholdings,
                union_dues_from=dues_from,
                funds_paid_this_year=funds_paid,
                union_dues_amount=dues,
                individual_elements=elements,
                sector=None if income is None else EmploymentSector.PRIVATE,
                weekly_hours=WeeklyHours(Decimal(week[0])) if week else None,
                full_time_weekly_hours=WeeklyHours(Decimal(week[1])) if week else None,
            ),
            employer=EmployerProfile(
                headcount=Headcount(60),
                second_level_premium=company_premium,
                subsector=subsector,
                contractual_funds=funds,
            ),
            prior_year=PriorYearTaxFacts(employment_income=income),
            facts=PeriodFacts(
                events=events, hourly_pay_elements=Decimal(0) if leave else None
            ),
            opening_state=replace(
                zero,
                accrual=replace(
                    zero.accrual, sickness_episodes=earlier, leave=LeaveAccount(leave)
                ),
            ),
        )
    )


def paid(result: PeriodResult, suffix: str) -> Decimal:
    """Return the amount of the items whose id ends in ``suffix``.

    Returns:
        Their sum, zero without one.
    """
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith(suffix)), Decimal(0)
    )
