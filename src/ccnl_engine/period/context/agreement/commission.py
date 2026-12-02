"""The pay of a worker paid by commission on the run's CCNL."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.proration.hourly_rules import hourly_ratio
from ccnl_engine.variable_pay.commission.guarantee import with_commission_guarantee
from ccnl_engine.variable_pay.commission.rules import with_commission_average
from ccnl_engine.variable_pay.inputs import BonusEvent

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["with_commission_pay"]


def with_commission_pay(
    ccnl: CCNL, request: PeriodCalculationRequest, as_of: date
) -> CCNL:
    """Return the CCNL with the commission average, fixed part and minimum.

    Returns:
        The CCNL whose level pays the commission average of an extra month,
        the fixed part agreed with a commission worker and the top-up to the
        CCNL minimum of a regular month.
    """
    run_kind = "regular" if request.run is None else str(request.run.run_kind)
    ccnl = with_commission_average(
        ccnl,
        request.level_code,
        run_kind,
        request.commission_average,
        request.roles or frozenset(),
    )
    commissions = sum(
        (
            event.amount
            for event in request.events
            if isinstance(event, BonusEvent) and event.kind == "commission"
        ),
        Decimal(0),
    )
    return with_commission_guarantee(
        ccnl,
        request.level_code,
        as_of,
        request.commission_fixed_part,
        commissions,
        hourly_ratio(request.weekly_hours, request.full_time_weekly_hours),
        regular=run_kind == "regular",
    )
