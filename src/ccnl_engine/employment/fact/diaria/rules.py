"""Missing average of an agreed diaria on the runs that pay a share of it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.event.facade import SicknessEpisode, WorkInjuryEvent
from ccnl_engine.leave.inputs import ferie_days_taken
from ccnl_engine.run.models import RunKind
from ccnl_engine.variable_pay.travel.agreed.rules import clause_of

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["DIARIA_FACT", "diaria_issue"]

DIARIA_FACT = "agreed_diaria_average"
_EXTRA_MONTHS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def diaria_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of an agreed diaria whose average is not stated.

    Returns:
        A provisional notice that does not block the payment, on an extra
        month, a month with ferie, sickness or injury or the run that closes the
        employment of a level whose agreed diaria is pay in part; else
        ``None``.
    """
    request = ctx.request
    ill = (SicknessEpisode, WorkInjuryEvent)
    reads = (
        ctx.run_kind in _EXTRA_MONTHS
        or ctx.closes_employment
        or ferie_days_taken(request.events) > 0
        or any(isinstance(event, ill) for event in request.events)
    )
    clause = clause_of(ctx.contract.ccnl, request.level_code)
    if not reads or clause is None or request.agreed_diaria_average is not None:
        return None
    return CalculationIssue(
        code="agreed_diaria_average_unknown",
        capability="base_salary",
        message=(
            f"{clause.pay_share:.0%} of a diaria fissa agreed with the worker is "
            "pay for the extra months, the ferie, the sickness and injury and "
            "the indemnities of the termination, and its monthly average is not "
            "stated: the run pays none; state PeriodFacts.agreed_diaria_average, zero "
            "for a worker without a diaria fissa"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=DIARIA_FACT,
        blocks=False,
    )
