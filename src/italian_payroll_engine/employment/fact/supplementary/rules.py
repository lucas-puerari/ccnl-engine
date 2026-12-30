"""Notice of the unstated average for deferred supplementary work."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.working_time.event_kinds import OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def supplementary_average_issue(ctx: RunContext) -> CalculationIssue | None:
    """Report plain supplementary hours whose deferred average is unknown.

    Returns:
        One non-blocking notice for an elected plain supplementary event under
        a clause for deferred settlement, otherwise ``None``.
    """
    work = ctx.contract.ccnl.work_rules
    request = ctx.request
    if (
        work is None
        or work.deferred_supplementary_work is None
        or request.supplementary_average is not None
        or not any(
            isinstance(event, OvertimeEvent)
            and event.kind
            in {OvertimeKind.SUPPLEMENTARY, OvertimeKind.SUPPLEMENTARY_NIGHT}
            and event.multiplier == Decimal("1.00")
            for event in request.events
        )
    ):
        return None
    return CalculationIssue(
        code="supplementary_average_unstated",
        capability="base_salary",
        message=(
            "plain supplementary hours also count in the thirteenth, fourteenth "
            "and ferie: state PeriodFacts.supplementary_average when these are "
            "paid, zero for none; this run pays no deferred average"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="supplementary_average",
        blocks=False,
    )
