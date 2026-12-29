"""Handler of the month whose extra-month ratei are paid with it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.extra_month.monthly.inputs import FEATURE

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.extra_month.monthly.inputs import MonthlyRateiEvent

__all__ = ["_handle_monthly_ratei"]


def _handle_monthly_ratei(
    event: MonthlyRateiEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Record that the month pays its ratei, where the CCNL allows it.

    Returns:
        No item and no posting: the ratei are paid as extra-month earnings of
        the run (:mod:`~italian_payroll_engine.extra_month.monthly.services`).

    Raises:
        MissingRuleError: When the CCNL does not let the employer pay them so.
    """
    ccnl = ctx.hourly.ccnl
    work = None if ccnl is None else ccnl.work_rules
    clause = None if work is None else work.monthly_extra_months
    if clause is None:
        msg = "the CCNL does not let this employer pay the extra months by the month"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=FEATURE,
            remediation="Leave the event out, or state the sub-sector of the employer.",
        )
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="monthly_ratei",
        rule=f"{ctx.hourly.ruleset}:work_rules.monthly_extra_months",
        rule_version=ctx.hourly.version,
        inputs={"month": f"{event.event_date:%Y-%m}"},
        source=clause.location,
    )
    return EventEffect(decisions=[decision])
