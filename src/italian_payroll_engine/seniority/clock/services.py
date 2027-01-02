"""Compute the service and increment clocks used by regular pay."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.payment_day.rules import service_pay_date
from italian_payroll_engine.pension_fund.conversion.services import (
    kept_seniority_months,
    seniority_conversion,
)
from italian_payroll_engine.seniority.age.rules import age_rule, months_from_age
from italian_payroll_engine.seniority.credit.rules import credited_increment_months
from italian_payroll_engine.seniority.freeze.rules import (
    freezes_at,
    freezes_of_hire,
    months_in_cohort,
    months_without_freeze,
)
from italian_payroll_engine.seniority.maturation.rules import next_january_months
from italian_payroll_engine.seniority.services import seniority_months_at

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def service_clocks(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    worker_category: WorkerCategory | None,
    pay: date,
    level_code: str,
) -> tuple[int | None, int | None]:
    """Find the service recognised on the pay date.

    Returns:
        Ordinary service and service for increments, before a nomination reset.
    """
    hired_on = getattr(request.employment_period, "started_on", None)
    service_on = service_pay_date(pay, ccnl, request.employment_period)
    months = seniority_months_at(
        request.seniority,
        service_on,
        ccnl.parameters.seniority_increments.mid_month_days,
    )
    if months is not None and seniority_conversion(ccnl, request):
        months = kept_seniority_months(request)
    elif months is not None and request.seniority is not None:
        increments = ccnl.parameters.seniority_increments
        months = months_without_freeze(
            months_from_age(
                months,
                age_rule(increments.counted_from_age, worker_category),
                request.seniority.birth_date,
                hired_on,
                service_on,
            ),
            freezes_of_hire(
                freezes_at(increments, level_code),
                months,
                service_on,
                hired_on,
            ),
            request.seniority.as_of,
            service_on,
        )
        months = months_in_cohort(
            months,
            increments.hired_until,
            service_on,
            hired_on,
        )
    # An unknown apprenticeship duration counts the service alone (a lower
    # bound); other service-gated elements use the ordinary service months.
    increment_months = credited_increment_months(
        months, ccnl.parameters.seniority_increments, request
    )
    if increment_months is not None and request.seniority is not None:
        increment_months = max(
            0, increment_months + (request.seniority.step_months_adjustment or 0)
        )
        if ccnl.parameters.seniority_increments.effective_from == "next_january":
            increment_months = next_january_months(
                request.seniority, pay, increment_months
            )
    return months, increment_months
