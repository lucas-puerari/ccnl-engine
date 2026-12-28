"""Missing average of the commissions on the runs that pay an institute on it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.sunday_holiday.services import sunday_holiday
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.employment.fact.diaria.rules import (
    HOLDING_ABSENCES,
    TFR_SUSPENSIONS,
    pays_lapsed_permits,
)
from ccnl_engine.event.facade import LeaveTakenEvent, NightShiftEvent, OvertimeEvent
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.run.models import RunKind
from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
from ccnl_engine.variable_pay.commission.history.rules import unknown_months
from ccnl_engine.variable_pay.commission.window.rules import (
    Window,
    commission_worker,
    field_of,
    suspension_average,
    window_amount,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import date

    from ccnl_engine.period.context.services import RunContext

__all__ = ["averages_read", "commission_issues"]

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
    ccnl, request = ctx.contract.ccnl, ctx.request
    if ctx.closes_employment and not commission_worker(ccnl, request):
        yield Window.LEAVE
    if ctx.closes_employment or pays_lapsed_permits(ctx) or sunday_holiday(ctx).items:
        yield Window.OTHER


def averages_read(ctx: RunContext) -> dict[str, list[Window]]:
    """Return the averages the institutes of the run read.

    Returns:
        By field of ``CommissionFacts``, the windows that read it; empty for a
        worker without commissions.
    """
    read: dict[str, list[Window]] = {}
    for window in dict.fromkeys(_windows(ctx)):
        name = field_of(ctx.contract.ccnl, ctx.request, window)
        if name is not None:
            read.setdefault(name, []).append(window)
    return read


def commission_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the missing averages of a worker paid by commission.

    Returns:
        One blocker per field the institutes of the run read that neither the
        caller nor the closed months give, naming them; empty for a worker
        without commissions.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    missing = {
        name: windows
        for name, windows in averages_read(ctx).items()
        if window_amount(ccnl, request, windows[0]) is None
    }
    issues = tuple(
        _issue(name, windows, unknown_months(request, name))
        for name, windows in missing.items()
    )
    if Window.OTHER.value not in missing and _tfr_unknown(ctx):
        return (*issues, _tfr_issue())
    return issues


def _tfr_unknown(ctx: RunContext) -> bool:
    """Return whether the TFR of a suspension needs an average not stated.

    Returns:
        ``True`` for a worker whose absences are paid without the commissions
        their TFR holds (Alimentaristi cooperative art. 57).
    """
    away = any(isinstance(event, TFR_SUSPENSIONS) for event in ctx.request.events)
    return away and suspension_average(ctx.contract.ccnl, ctx.request) is None


def _tfr_issue() -> CalculationIssue:
    """Return the blocker of the average the TFR alone reads.

    Returns:
        A missing-fact issue: the TFR base holds the fixed part only.
    """
    return CalculationIssue(
        code=f"commission_{Window.OTHER.value}_unknown",
        capability="tfr",
        message=(
            "the worker is paid by commission and the TFR of the sickness, injury "
            "or leave holds their average, which is not stated: the TFR base holds "
            f"the fixed part only; state CommissionFacts.{Window.OTHER.value}, zero "
            "for none"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=Window.OTHER.value,
    )


def _issue(
    name: str, windows: list[Window], unknown: tuple[date, ...]
) -> CalculationIssue:
    """Return the blocker of the unstated ``name`` the ``windows`` read.

    ``unknown`` are the months of the average the state does not hold.

    Returns:
        A missing-fact issue: the run pays the institutes without commissions.
    """
    institutes = ", ".join(_INSTITUTES[w][1] for w in windows)
    months = ", ".join(f"{month:%Y-%m}" for month in unknown)
    return CalculationIssue(
        code=f"commission_{name}_unknown",
        capability=_INSTITUTES[windows[0]][0],
        message=(
            f"the worker is paid by commission and the {institutes} hold their "
            "average, which is not stated: the run pays the fixed part only; state "
            f"CommissionFacts.{name}, zero for none"
            f"{f' (months not closed here: {months})' if months else ''}"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=name,
    )
