"""Missing average of the commissions on the runs that pay an institute on it."""

from __future__ import annotations

from itertools import starmap
from typing import TYPE_CHECKING

from ccnl_engine.compensation.sunday_holiday.services import sunday_holiday
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.employment.fact.diaria.rules import (
    HOLDING_ABSENCES,
    pays_lapsed_permits,
)
from ccnl_engine.event.facade import LeaveTakenEvent, NightShiftEvent, OvertimeEvent
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.run.models import RunKind
from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
from ccnl_engine.variable_pay.commission.window.rules import (
    Window,
    field_of,
    window_amount,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ccnl_engine.period.context.services import RunContext

__all__ = ["commission_issues"]

#: Each window, the capability of its institute and how a message names it.
_INSTITUTES = {
    Window.THIRTEENTH: ("base_salary", "tredicesima"),
    Window.FOURTEENTH: ("base_salary", "quattordicesima"),
    Window.LEAVE: ("leave", "ferie"),
    Window.NOTICE: ("termination_notice", "indemnity in place of the notice"),
    Window.OVERTIME: ("overtime", "premiums on the hour of the retribuzione di fatto"),
    Window.OTHER: (
        "base_salary",
        "paid absences, holidays on a Sunday and residual leave",
    ),
}


def _of_event(event: object) -> Window | None:
    """Return the window the institute of ``event`` reads.

    Returns:
        ``None`` for an event that holds no average.
    """
    if isinstance(event, LeaveTakenEvent) and event.bucket is LeaveBucket.FERIE:
        return Window.LEAVE
    if isinstance(event, HOLDING_ABSENCES):
        return Window.OTHER
    if isinstance(event, NoticeIndemnityEvent):
        return Window.NOTICE
    if isinstance(event, OvertimeEvent) and event.hourly_rate is None:
        return Window.OVERTIME
    if isinstance(event, NightShiftEvent) and event.supplement_amount is None:
        return Window.OVERTIME
    return None


def _windows(ctx: RunContext) -> Iterator[Window]:
    """Yield the windows the institutes of the run read.

    Yields:
        The window of the extra month and of each rateo paid, of each event,
        and that of the other institutes of the month or of the termination.
    """
    kinds = {ctx.run_kind.value}
    kinds |= {s.kind.value for s in ctx.settlements if s.accrued > 0}
    if RunKind.THIRTEENTH.value in kinds:
        yield Window.THIRTEENTH
    if RunKind.FOURTEENTH.value in kinds:
        yield Window.FOURTEENTH
    for event in ctx.request.events:
        window = _of_event(event)
        if window is not None:
            yield window
    if ctx.closes_employment or pays_lapsed_permits(ctx) or sunday_holiday(ctx).items:
        yield Window.OTHER


def commission_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the missing averages of a worker paid by commission.

    Returns:
        One blocker per field the institutes of the run read and the caller
        does not state, naming them; empty for a worker without commissions.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    missing: dict[str, list[Window]] = {}
    for window in dict.fromkeys(_windows(ctx)):
        name = field_of(ccnl, request, window)
        if name is not None and window_amount(ccnl, request, window) is None:
            missing.setdefault(name, []).append(window)
    return tuple(starmap(_issue, missing.items()))


def _issue(name: str, windows: list[Window]) -> CalculationIssue:
    """Return the blocker of the unstated ``name`` the ``windows`` read.

    Returns:
        A missing-fact issue: the run pays the institutes without commissions.
    """
    institutes = ", ".join(_INSTITUTES[w][1] for w in windows)
    return CalculationIssue(
        code=f"commission_{name}_unknown",
        capability=_INSTITUTES[windows[0]][0],
        message=(
            f"the worker is paid by commission and the {institutes} hold their "
            "average, which is not stated: the run pays the fixed part only; state "
            f"CommissionFacts.{name}, zero for none"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=name,
    )
