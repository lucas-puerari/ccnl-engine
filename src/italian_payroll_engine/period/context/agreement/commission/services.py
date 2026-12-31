"""The pay of a worker paid by commission on the run's CCNL."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.hourly.rules import hourly_ratio
from italian_payroll_engine.variable_pay.commission.guarantee.services import (
    with_commission_guarantee,
)
from italian_payroll_engine.variable_pay.commission.rules import paid_absence_commission
from italian_payroll_engine.variable_pay.commission.window.rules import (
    check_commission,
    month_commissions,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["with_commission_pay"]


def with_commission_pay(
    ccnl: CCNL, request: PeriodCalculationRequest, as_of: date
) -> CCNL:
    """Return the CCNL with the fixed part and the minimum of the month.

    Returns:
        The CCNL whose level pays the fixed part agreed with a commission
        worker and the top-up to the CCNL minimum of a regular month.
    """
    check_commission(ccnl, request)
    facts = request.commission
    return with_commission_guarantee(
        ccnl,
        request.level_code,
        as_of,
        None if facts is None else facts.fixed_part,
        month_commissions(request),
        hourly_ratio(request.weekly_hours, request.full_time_weekly_hours),
        regular=request.run is None or request.run.run_kind == "regular",
        paid_absences=paid_absence_commission(
            ccnl, request, as_of, request.days_without_commissions
        ),
        suspensions=paid_absence_commission(ccnl, request, as_of),
    )
