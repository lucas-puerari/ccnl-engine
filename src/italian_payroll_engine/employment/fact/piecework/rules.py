"""Missing average of the piecework in the pay and the TFR of the days away."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.diaria.rules import TFR_SUSPENSIONS
from italian_payroll_engine.event.facade import PieceworkEvent
from italian_payroll_engine.variable_pay.tfr.rules import piecework_in_tfr

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["piecework_issue"]

_FACT = "piecework_hourly_average"


def piecework_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a pieceworker away whose average is not stated.

    Returns:
        A provisional notice that does not block the payment, for a worker with the
        role the CCNL names or with piecework in the month, in a sickness, an injury
        or a leave whose TFR holds it; else ``None``.
    """
    work, request = ctx.contract.ccnl.work_rules, ctx.request
    rules = None if work is None else work.piecework
    if rules is None or request.piecework_hourly_average is not None:
        return None
    paid_by_it = rules.premium_role in (request.roles or ()) or any(
        isinstance(event, PieceworkEvent) for event in request.events
    )
    away = any(isinstance(event, TFR_SUSPENSIONS) for event in request.events)
    if not (paid_by_it and away):
        return None
    held = " and the TFR of these and of the other protected leaves hold"
    held = held if piecework_in_tfr(ctx.contract.ccnl) else " holds"
    return CalculationIssue(
        code=f"{_FACT}_unknown",
        capability="piecework",
        message=(
            "the worker is paid by piecework and the pay of the sickness, injury and "
            f"maternity{held} the average profit, which is not stated: the run pays "
            f"none; state PeriodFacts.{_FACT}, the hourly average of the quarter "
            "before unless the CCNL names another time, zero for none"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=_FACT,
        blocks=False,
    )
