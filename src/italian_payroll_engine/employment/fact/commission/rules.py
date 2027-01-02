"""Missing average of the commissions on the runs that pay an institute on it."""

from __future__ import annotations

from itertools import starmap
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.sunday_holiday.services import sunday_holiday
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.diaria.rules import (
    HOLDING_ABSENCES,
    TFR_SUSPENSIONS,
    pays_lapsed_permits,
)
from italian_payroll_engine.event.facade import (
    LeaveTakenEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.variable_pay.commission.window.rules import (
    Window,
    commission_worker,
    field_of,
    notice_only_average,
    suspension_average,
    window_amount,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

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
    ccnl, request = ctx.contract.ccnl, ctx.request
    if ctx.closes_employment and not commission_worker(ccnl, request):
        yield Window.LEAVE
    if ctx.closes_employment or pays_lapsed_permits(ctx) or sunday_holiday(ctx).items:
        yield Window.OTHER


def commission_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the missing averages of a worker paid by commission.

    Returns:
        One blocker per field the institutes of the run read and the caller
        does not state, naming them; a notice for the average that only the
        notice indemnity holds; empty for a worker without either.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    missing: dict[str, list[Window]] = {}
    notices: tuple[CalculationIssue, ...] = ()
    for window in dict.fromkeys(_windows(ctx)):
        if window is Window.NOTICE and notice_only_average(ccnl, request) is None:
            notices = (_notice_average(ccnl),)
            continue
        name = field_of(ccnl, request, window)
        if name is not None and window_amount(ccnl, request, window) is None:
            missing.setdefault(name, []).append(window)
    issues = (*starmap(_issue, missing.items()), *notices)
    if Window.OTHER.value not in missing and _tfr_unknown(ctx):
        return (*issues, _tfr_issue())
    return issues


def _notice_average(ccnl: CCNL) -> CalculationIssue:
    """Return the notice of the average the notice indemnity leaves out.

    Returns:
        An issue that does not block, with the twelfth of the yearly award.
    """
    award = ccnl.parameters.attendance_award
    size = (
        ""
        if award is None
        else f" (a yearly award of {award.target_amount} is "
        f"{money(award.target_amount / 12)} a month)"
    )
    return CalculationIssue(
        code="notice_variable_average_unstated",
        capability="termination_notice",
        message=(
            "the indemnity in place of the notice holds no average of the yearly "
            f"award and of the continuous daily allowances{size}: state their "
            "monthly average of the last three years, or of the shorter service, in "
            f"CommissionFacts.{Window.NOTICE.value}, zero for none"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=Window.NOTICE.value,
        blocks=False,
    )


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
