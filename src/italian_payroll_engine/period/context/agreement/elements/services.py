"""The pay elements a run adds to or removes from the CCNL of its level.

Provincial and second-level elements the employer replaces, the elements of
an employer option the choice excludes, the provincial
table of the work province, the worker's individual elements, the element of
a fund the employer omits, the employer's second-level elements and rates, the
tasks entrusted to the worker and the commission pay, applied in this order at
the competence date.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.accrual_rule.rules import (
    with_fixed_term_accrual,
)
from italian_payroll_engine.compensation.elastic_allowance.rules import (
    with_elastic_allowance,
)
from italian_payroll_engine.compensation.hourly.rate.role.rules import with_role_minimum
from italian_payroll_engine.compensation.individual.rules import (
    price_individual_elements,
)
from italian_payroll_engine.compensation.option_element.rules import (
    with_option_elements,
)
from italian_payroll_engine.compensation.part_time.rules import with_part_time_pay
from italian_payroll_engine.compensation.provincial_element.services import (
    without_replaced_elements,
)
from italian_payroll_engine.compensation.rest_extension.rules import with_rest_extension
from italian_payroll_engine.compensation.second_level.rules import (
    with_second_level_elements,
)
from italian_payroll_engine.compensation.task.rules import with_assigned_tasks
from italian_payroll_engine.fund.health.alternative.pay.rules import with_fund_elements
from italian_payroll_engine.period.context.agreement.commission.services import (
    with_commission_pay,
)
from italian_payroll_engine.territorial.absence.rules import daily_hours, deducted_days
from italian_payroll_engine.territorial.rules import with_territorial_elements
from italian_payroll_engine.variable_pay.piecework.average.rules import (
    check_piecework_average,
)
from italian_payroll_engine.working_time.supplement.employer.rules import (
    with_second_level_rates,
)

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.territorial.models import TerritorialTable
    from italian_payroll_engine.territorial.rules import TerritorialGap

__all__ = ["PayElements", "with_pay_elements"]


@dataclass(frozen=True)
class PayElements:
    """The CCNL of a run with its pay elements, and the facts left open.

    Attributes:
        ccnl: The CCNL with the elements of the run.
        provincial_unknown: Codes of the national elements a provincial
            element may replace, left out.
        premium_unknown: Codes of the elements a second-level premium may
            replace, left out.
        option_unstated: Option and element codes of the elements of the
            level left to an employer choice not stated.
        territorial_gap: Why the provincial table is not applied.
        territorial_unpriced: Codes of the provincial elements left out.
        individual_decisions: Decisions from the award or promotion settlement.
    """

    ccnl: CCNL
    provincial_unknown: tuple[str, ...] = ()
    premium_unknown: tuple[str, ...] = ()
    option_unstated: tuple[tuple[str, str], ...] = ()
    territorial_gap: TerritorialGap | None = None
    territorial_unpriced: tuple[str, ...] = ()
    individual_decisions: tuple[CalculationDecision, ...] | None = None


def with_pay_elements(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    competence: date,
    tables: tuple[TerritorialTable, ...],
    category: WorkerCategory | None,
) -> PayElements:
    """Return ``ccnl`` with the pay elements of the run's employer and worker.

    A fixed term counts its ratei by the clause the CCNL has for it
    (:func:`with_fixed_term_accrual`), one extended by the rest of its
    overtime by the clause of the extension (:func:`with_rest_extension`); an allowance
    agreed in place of the clause premiums is paid and takes them out
    (:func:`with_elastic_allowance`), as are the clauses on the pay of a part time
    (:func:`with_part_time_pay`).

    Returns:
        The CCNL, with the facts its elements leave open.
    """
    employer = request.employer
    level_code = request.level_code
    ccnl = with_fixed_term_accrual(ccnl, request.contract_type)
    ccnl = with_rest_extension(
        ccnl, request.contract_type, request.employment_period, employer.options
    )
    ccnl = with_elastic_allowance(ccnl, request.elastic_clause_allowance)
    ccnl = with_part_time_pay(ccnl, request, competence)
    ccnl, provincial_unknown = without_replaced_elements(
        ccnl,
        level_code,
        "provincial_element",
        employer.provincial_pay_element,
        competence,
    )
    ccnl, premium_unknown = without_replaced_elements(
        ccnl,
        level_code,
        "second_level_premium",
        employer.second_level_premium,
        competence,
    )
    ccnl, option_unstated = with_option_elements(
        ccnl, level_code, employer.options, competence
    )
    territorial = with_territorial_elements(
        ccnl,
        tables,
        request.work_province,
        category,
        level_code,
        competence,
        deducted_days(
            request.events, competence, _daily_hours(ccnl, request, competence)
        ),
        employer.territorial_shares,
    )
    ccnl = with_role_minimum(territorial.ccnl, request, category)
    ccnl, individual_decisions = price_individual_elements(
        ccnl,
        level_code,
        request.individual_elements,
        competence,
        request.seniority,
        request=request,
        category=category,
    )
    ccnl = with_fund_elements(ccnl, request, competence, category)
    ccnl = with_second_level_elements(
        ccnl, level_code, employer.second_level_elements, competence
    )
    check_piecework_average(ccnl, request)
    ccnl = with_assigned_tasks(ccnl, request, competence)
    ccnl = with_commission_pay(ccnl, request, competence)
    ccnl = with_second_level_rates(
        ccnl, level_code, employer.second_level_rates, competence
    )
    return PayElements(
        ccnl,
        provincial_unknown,
        premium_unknown,
        option_unstated,
        territorial.gap,
        territorial.unpriced,
        individual_decisions,
    )


def _daily_hours(
    ccnl: CCNL, request: PeriodCalculationRequest, day: date
) -> Decimal | None:
    """Return the hours of the worker's day the hours of a permit are read in.

    Returns:
        The stated weekly hours (part time, else full time) over six, else
        the CCNL hourly divisor over 26.
    """
    weekly = request.weekly_hours or request.full_time_weekly_hours
    period = ccnl.parameters.hourly_divisor.period_at(day)
    return daily_hours(
        None if weekly is None else weekly.value,
        None if period is None else period.value,
    )
