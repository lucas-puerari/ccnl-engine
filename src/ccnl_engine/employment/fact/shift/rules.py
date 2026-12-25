"""Missing average of the shift premiums the tredicesima of a CCNL holds."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.event.facade import NightShiftEvent, ShiftWorkEvent
from ccnl_engine.run.models import RunKind
from ccnl_engine.variable_pay.shift_premium.rules import holds_shift_premiums

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["SHIFT_AVERAGE_FACT", "shift_average_issue"]

SHIFT_AVERAGE_FACT = "thirteenth_shift_average"


def _regular_shifts(request: PeriodCalculationRequest) -> bool:
    """Return whether the request states shifts that are not occasional.

    Returns:
        ``True`` with the shifts of the rotation (``Employment.weekly_shifts``,
        ``qualifying_shifts``), or with a shift of the run that is not said to be
        occasional.
    """
    if request.weekly_shifts or request.qualifying_shifts:
        return True
    return any(
        (isinstance(event, ShiftWorkEvent) and event.regular is not False)
        or (isinstance(event, NightShiftEvent) and event.regular is True)
        for event in request.events
    )


def _pays_thirteenth(ctx: RunContext) -> bool:
    """Return whether the run pays some of the tredicesima.

    Returns:
        ``True`` on its own run and on one that closes the employment with
        ratei of it.
    """
    return ctx.run_kind is RunKind.THIRTEENTH or any(
        rateo.kind.value == RunKind.THIRTEENTH.value and rateo.accrued > 0
        for rateo in ctx.settlements
    )


def shift_average_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing average of the shift premiums of a worker on shifts.

    Returns:
        A missing-fact issue on a run that pays the tredicesima, or ratei of it,
        to a worker whose shifts are known not to be occasional; else ``None``.
    """
    request = ctx.request
    if (
        request.thirteenth_shift_average is not None
        or not holds_shift_premiums(ctx.contract.ccnl)
        or not _pays_thirteenth(ctx)
        or not _regular_shifts(request)
    ):
        return None
    return CalculationIssue(
        code=f"{SHIFT_AVERAGE_FACT}_unknown",
        capability="base_salary",
        message=(
            "the worker is on shifts and the tredicesima holds the average of the "
            "shift premiums of the year, which is not stated: the run pays none; "
            f"state PeriodFacts.{SHIFT_AVERAGE_FACT}, zero for none"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=SHIFT_AVERAGE_FACT,
    )
