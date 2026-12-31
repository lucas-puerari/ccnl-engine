"""The incidence of the supplementary hours on the percentages and the TFR.

Edilizia ANCE Art. 78: the supplementary hours of a horizontal part-time
operaio are paid at the direct hourly pay plus 20% of the Art. 24 point 3
elements, a compensation "che avrà incidenza su tutti gli istituti
retributivi legali e contrattuali, indiretti e differiti, compresi le
contribuzioni e gli accantonamenti in Cassa Edile".  The CCNL states the
weight of a supplementary hour in those bases (``HourlyPay.supplementary_factor``,
1.20: the hour and its 20%): the percentages on the hours worked (the riposi
annui, the Cassa Edile accrual) count each supplementary hour at that weight,
and the TFR takes the same compensation, which the overtime policy leaves
out of its base.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.hourly.base.rules import percentage_base
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.event_kinds import OvertimeKind

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["supplementary_hours", "supplementary_tfr"]

_ZERO = Decimal(0)


def supplementary_hours(ccnl: CCNL, events: Iterable[object]) -> Decimal:
    """Return the weighted supplementary hours the percentages add.

    Returns:
        The hours of the supplementary overtime events times the weight the
        CCNL gives them, 0 when it gives none.
    """
    spec = ccnl.parameters.hourly_pay
    factor = None if spec is None else spec.supplementary_factor
    if factor is None:
        return _ZERO
    hours = sum(
        (
            e.hours
            for e in events
            if isinstance(e, OvertimeEvent)
            and e.kind in {OvertimeKind.SUPPLEMENTARY, OvertimeKind.SUPPLEMENTARY_NIGHT}
        ),
        _ZERO,
    )
    return hours * factor


def supplementary_tfr(ctx: RunContext) -> Decimal:
    """Return the TFR quota of the supplementary compensation of the run.

    The weighted supplementary hours are paid at the hourly elements of the
    first percentage of the CCNL (Art. 24 point 4 of Edilizia ANCE): its base
    on the hours the run pays, over those hours.

    Returns:
        The compensation of the weighted supplementary hours over the TFR
        accrual divisor; 0 without such hours or without hours paid.
    """
    spec = ctx.contract.ccnl.parameters.hourly_pay
    hourly = ctx.proration.hourly
    extra = supplementary_hours(ctx.contract.ccnl, ctx.request.events)
    if spec is None or not spec.percentages or not extra:
        return _ZERO
    if hourly is None or not hourly.hours:
        return _ZERO
    paid = hourly.hours + (hourly.holiday_hours or _ZERO)
    base = percentage_base(ctx.chain, spec.percentages[0])
    divisor = ctx.contract.year_rules.tfr.accrual_divisor
    return money(base / paid * extra / divisor)
