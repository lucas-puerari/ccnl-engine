"""One payslip of a building worker of 2026, for the text oracles."""

from __future__ import annotations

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
)
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    EmploymentSector,
    LevelHours,
    NoPensionFund,
    PaidHolidayDays,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.compensation.individual.inputs import IndividualElement
    from italian_payroll_engine.compensation.second_level.inputs import (
        SecondLevelElement,
    )
    from italian_payroll_engine.contribution.exemption.inputs import (
        ContributionExemption,
    )
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import PersonalWithholding, ServiceLodging

__all__ = ["building_payslip"]

_HIRED = date(2025, 5, 1)


def building_payslip(
    worker: str,
    month: int = 3,
    *,
    year: int = 2026,
    run: PayrollRun | None = None,
    hours: int | None = None,
    at_levels: tuple[LevelHours, ...] = (),
    contributable: ContributableHours | None = None,
    events: tuple[WorkEvent, ...] = (),
    elements: tuple[SecondLevelElement, ...] = (),
    province: str | None = None,
    holidays: int | None = None,
    weekly: int | None = None,
    full_week: int = 40,
    individual: tuple[IndividualElement, ...] = (),
    hired: date = _HIRED,
    ended: date | None = None,
    probation: date | None = None,
    apprentice: Apprentice | None = None,
    dues: str | None = None,
    withholdings: tuple[PersonalWithholding, ...] = (),
    reduction: bool | None = None,
    exemption: ContributionExemption | None = None,
    lodging: ServiceLodging | None = None,
) -> PeriodResult:
    """Return the payslip of ``worker``: CCNL, level, category, then any role.

    Hired on 1 May 2025 unless ``hired`` (up to ``ended``, on trial to
    ``probation``), with 25,000 of
    employment income in the year before ``year``; ``hours`` are the
    ones worked by an operaio, ``at_levels`` those of them on the duties of a
    higher level, ``contributable`` those the contributions are on when they
    differ, and ``holidays`` the ones paid to him, ``province``
    that of the work; ``weekly`` the hours of a week, on a full time of ``full_week``;
    ``individual`` the elements of the worker alone; ``apprentice`` the contract
    of one, else a permanent one; ``dues`` those of a union a month;
    ``withholdings`` the sums taken off the net; ``reduction`` whether the
    firm has the yearly cut of the building contributions, ``exemption`` the one
    of the hire.

    Returns:
        The result of the run.
    """
    ccnl_id, level, category, *roles = worker.split()
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                individual_elements=individual,
                level_code=level,
                category=WorkerCategory(category),
                contract_type=apprentice or Permanent(),
                employment_period=EmploymentPeriod(
                    hired, ended, probation_until=probation
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                sector=EmploymentSector.PRIVATE,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(roles),
                service_lodging=lodging,
                personal_withholdings=withholdings,
                contribution_exemption=exemption,
                union_dues_from=None if dues is None else hired,
                union_dues_amount=None if dues is None else Decimal(dues),
                full_time_week_days=5,
                weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
                full_time_weekly_hours=(
                    None if weekly is None else WeeklyHours(Decimal(full_week))
                ),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                second_level_elements=elements,
                building_reduction=reduction,
            ),
            facts=PeriodFacts(
                events=events,
                ordinary_hours_worked=(
                    None
                    if hours is None
                    else ContributableHours(Decimal(hours), at_levels=at_levels)
                ),
                contributable_hours=contributable,
                work_province=province,
                paid_holiday_days=(
                    None if holidays is None else PaidHolidayDays(holidays)
                ),
            ),
            opening_state=fresh_tax_year(year),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(25_000)),
        )
    )
