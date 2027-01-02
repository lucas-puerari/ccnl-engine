"""Facts of the employment the pay of a run depends on, when not stated.

- The part-time fraction is ``weekly_hours / full_time_weekly_hours``
  (D.Lgs. 81/2015 art. 7 c. 2: the pay "è riproporzionato in ragione
  della ridotta entità della prestazione lavorativa").  Contracted hours
  without the full time of the contract give no fraction: the run computes
  the full-time pay and names the missing full time, never takes the
  contracted hours as full time.  The non-convivente domestic CCNL, paid
  by the hour, has its 40 hours as full time when the caller states none
  (:mod:`italian_payroll_engine.employment.full_time.rules`); the convivente one, whose
  monthly table the CCNL gives no rule to proportion, keeps the fact.
- A national element a provincial one replaces is paid only when the employer
  states that none is in force; unknown, the run leaves it out and says so.
- An allowance the CCNL restricts to a role is paid only to a worker who
  holds it.  ``Employment.roles`` left ``None`` does not state that the
  worker holds none: when the level has a role-restricted allowance in
  force, the run leaves it out and names the missing roles; for a role
  few workers hold (``Allowance.uncommon_role``) with a notice that does not
  block the run.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.named.rules import leave_seniority_issue
from italian_payroll_engine.agreement.cohort.rules import cohort_issue
from italian_payroll_engine.apprenticeship.completion.rules import benefit_hire_issue
from italian_payroll_engine.apprenticeship.valuation.rules import valuation_issue
from italian_payroll_engine.compensation.attendance.services import attendance_issue
from italian_payroll_engine.compensation.duties.services import duties_issues
from italian_payroll_engine.compensation.entry.step.rules import (
    chain_entry,
    hired_within_wait,
)
from italian_payroll_engine.compensation.equalisation.validators import (
    equalisation_issues,
)
from italian_payroll_engine.compensation.legacy_section.services import section_issues
from italian_payroll_engine.compensation.option_element.validators import (
    option_element_issues,
)
from italian_payroll_engine.compensation.payment_day.validators import (
    later_level_issue,
)
from italian_payroll_engine.compensation.presence.validators import presence_issues
from italian_payroll_engine.compensation.provincial_pay.rules import (
    provincial_wage_issue,
)
from italian_payroll_engine.compensation.seasonal.services import seasonal_rate_issue
from italian_payroll_engine.compensation.seasonal.validators import (
    seasonal_business_issue,
    seasonal_rate_excluded_issue,
)
from italian_payroll_engine.compensation.sunday_holiday.validators import (
    sunday_holiday_issues,
)
from italian_payroll_engine.compensation.task.validators import task_issues
from italian_payroll_engine.compensation.una_tantum.validators import una_tantum_issues
from italian_payroll_engine.compensation.welfare.rules import welfare_issue
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.employment.fact.category.rules import step_category_issue
from italian_payroll_engine.employment.fact.cigo.validators import cigo_activity_issue
from italian_payroll_engine.employment.fact.cohort.rules import cohort_allowance_issue
from italian_payroll_engine.employment.fact.entry_clause.rules import entry_clause_issue
from italian_payroll_engine.employment.fact.ferie_allowance.rules import (
    ferie_allowance_issue,
)
from italian_payroll_engine.employment.fact.fourteenth.rules import (
    fourteenth_headcount_issue,
)
from italian_payroll_engine.employment.fact.legacy_element.rules import (
    legacy_element_issue,
)
from italian_payroll_engine.employment.fact.passage.rules import (
    hire_date_notice,
    passage_issues,
)
from italian_payroll_engine.employment.fact.pay_table.rules import pay_table_issue
from italian_payroll_engine.employment.fact.premium.validators import premium_issue
from italian_payroll_engine.employment.fact.province.validators import (
    province_issues,
    provincial_issue,
)
from italian_payroll_engine.employment.fact.reflection.services import reflected_issues
from italian_payroll_engine.employment.fact.roles.validators import (
    ROLES_FACT,
    fixed_term_appointment_issue,
    piecework_issues,
    roles_issue,
    uncommon_role_issue,
)
from italian_payroll_engine.employment.fact.section.rules import main_subsector_issue
from italian_payroll_engine.employment.fact.subsector.validators import (
    SUBSECTOR_FACT,
    sector_issue,
    subsector_issues,
)
from italian_payroll_engine.employment.fact.supplementary.rules import (
    supplementary_average_issue,
)
from italian_payroll_engine.employment.fixed_term.probation.rules import (
    probation_length_issue,
)
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.employment.lodging.rules import lodging_issues
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.working_time.week.validators import unstated_week_issue

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "FULL_TIME_FACT",
    "NO_PAY_FACT",
    "ROLES_FACT",
    "SUBSECTOR_FACT",
    "cigo_activity_issue",
    "fact_issues",
    "full_time_issue",
    "level_start_issue",
    "no_pay_issue",
    "premium_issue",
    "roles_issue",
    "sector_issue",
    "subsector_issues",
]

FULL_TIME_FACT = "full_time_weekly_hours"
NO_PAY_FACT = "no_pay_due"
LEVEL_START_FACT = "level_started_on"


def level_start_issue(ctx: RunContext) -> CalculationIssue | None:
    """Name a missing entry-level start date before its mandatory cutoff.

    Returns:
        An incomplete base-salary issue, or ``None`` for ordinary levels,
        known entry dates and months after the absolute cutoff.
    """
    level = ctx.contract.level
    cutoff = level.transition_by
    if isinstance(ctx.request.contract_type, Apprentice):
        return None  # Its months of apprenticeship time the promotion.
    if (
        not (
            level.transition_after_months
            or level.transition_hire_bands
            or level.transition_category_months
        )
        or ctx.request.level_started_on is not None
        or (cutoff is not None and ctx.contract.tctx.competence >= cutoff)
    ):
        return None
    period = ctx.request.employment_period
    if period is not None and (
        chain_entry(ctx.contract.ccnl, level)
        or hired_within_wait(level, period.started_on, ctx.contract.tctx.competence)
    ):
        return None
    return CalculationIssue(
        code="entry_level_start_unknown",
        capability="base_salary",
        message=(
            "the months in the entry level are unknown: the junior minimum "
            "shown is provisional; state Employment.level_started_on"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=LEVEL_START_FACT,
    )


def level_service_issue(ctx: RunContext) -> CalculationIssue | None:
    """Block pay when an applicable level-tenure allowance lacks its start date.

    A stated hire later than the allowance's minimum tenure rules it out
    even if the level entry date is unknown: the level cannot predate hire.

    Returns:
        An incomplete base-salary issue, or ``None`` if no relevant gate
        needs a missing level entry date.
    """
    if ctx.request.level_started_on is not None:
        return None
    competence = ctx.contract.tctx.competence
    hire = (
        None
        if ctx.request.employment_period is None
        else ctx.request.employment_period.started_on
    )
    if not any(
        a.level_service
        and a.monthly.applies_on(competence)
        and a.held_by(ctx.request.held_roles)
        and (
            hire is None
            or a.service_months_threshold is None
            or (competence.year - hire.year) * 12
            + competence.month
            - hire.month
            - (competence.day < hire.day)
            >= a.service_months_threshold
        )
        for a in ctx.contract.level.fixed_allowances
    ):
        return None
    return CalculationIssue(
        code="level_service_unknown",
        capability="base_salary",
        message="years in the level are unknown; state Employment.level_started_on",
        status=CalculationStatus.INCOMPLETE,
        fact=LEVEL_START_FACT,
    )


def no_pay_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of an absence whose pay is not stated.

    The days of an absence for which no pay at all is due leave the days of
    the art. 13 TUIR deductions (AdE circ. 15/E/2007 par. 1.5.1), a strike
    does not: only a withholding employer computes them.

    Returns:
        An incomplete issue naming ``no_pay_due`` when an absence of the
        run leaves it unknown, else ``None``.
    """
    if not ctx.withholding_agent or not any(
        isinstance(e, AbsenceEvent) and e.no_pay_due is None for e in ctx.request.events
    ):
        return None
    return CalculationIssue(
        code="deduction_days_unknown",
        capability="irpef",
        message=(
            "an absence of the run does not state whether any pay is due for "
            "its days: the days of the art. 13 TUIR deductions count them; "
            "state AbsenceEvent.no_pay_due"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=NO_PAY_FACT,
    )


def full_time_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of contracted hours without a full time.

    Returns:
        An incomplete issue naming ``full_time_weekly_hours`` when only the
        weekly hours are stated, else ``None``; never on a flat-pay regime.
    """
    request = ctx.request
    hours = request.weekly_hours
    flat = ctx.contract.ccnl.parameters.flat_pay_max_weekly_hours is not None
    if hours is None or request.full_time_weekly_hours is not None or flat:
        return None
    return CalculationIssue(
        code="full_time_hours_unknown",
        capability="base_salary",
        message=(
            f"the employment states {hours.value} weekly hours but not the "
            "full time of the contract: the part-time fraction is "
            "undetermined, the amounts shown are those of full time; state "
            "Employment.full_time_weekly_hours"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=FULL_TIME_FACT,
    )


def fact_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the issues of the employment facts, in a fixed order.

    Returns:
        The issue of each fact in the order below, ``None`` when not raised.
    """
    return (
        benefit_hire_issue(ctx),
        valuation_issue(ctx),
        level_start_issue(ctx),
        level_service_issue(ctx),
        later_level_issue(ctx),
        entry_clause_issue(ctx),
        step_category_issue(ctx),
        full_time_issue(ctx),
        unstated_week_issue(ctx),
        no_pay_issue(ctx),
        roles_issue(ctx),
        fixed_term_appointment_issue(ctx),
        uncommon_role_issue(ctx),
        *passage_issues(ctx),
        *hire_date_notice(ctx),
        *duties_issues(ctx),
        *piecework_issues(ctx),
        supplementary_average_issue(ctx),
        ferie_allowance_issue(ctx),
        *presence_issues(ctx),
        *attendance_issue(ctx),
        provincial_issue(ctx),
        provincial_wage_issue(ctx),
        premium_issue(ctx),
        seasonal_rate_issue(ctx),
        seasonal_rate_excluded_issue(ctx),
        *equalisation_issues(ctx),
        *option_element_issues(ctx),
        sector_issue(ctx),
        cigo_activity_issue(ctx),
        *subsector_issues(ctx),
        main_subsector_issue(ctx),
        fourteenth_headcount_issue(ctx),
        legacy_element_issue(ctx),
        pay_table_issue(ctx),
        *reflected_issues(ctx),
        *province_issues(ctx),
        *sunday_holiday_issues(ctx),
        seasonal_business_issue(ctx),
        *lodging_issues(ctx),
        *task_issues(ctx),
        cohort_issue(ctx),
        cohort_allowance_issue(ctx),
        *section_issues(ctx),
        *una_tantum_issues(ctx),
        welfare_issue(ctx),
        probation_length_issue(ctx),
        leave_seniority_issue(ctx),
    )
