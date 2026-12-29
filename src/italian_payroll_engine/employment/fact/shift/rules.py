"""Missing average of the shift premiums the normal pay of a CCNL holds."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.sunday_holiday.services import sunday_holiday
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.diaria.rules import pays_lapsed_permits
from italian_payroll_engine.event.facade import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    NightShiftEvent,
    PaternityLeaveEvent,
    PollingDutyEvent,
    ShiftWorkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.variable_pay.shift_premium.rules import holds_shift_premiums

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["SHIFT_AVERAGE_FACT", "presence_average_issue", "shift_average_issue"]

PRESENCE_AVERAGE_FACT = "thirteenth_presence_average"

SHIFT_AVERAGE_FACT = "shift_premium_average"
#: Absences paid on the normal pay, and the paternity, whose TFR holds it.  Not the
#: ferie and the permits: the caller states the shifts those days had.
_HOLDING = (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    NoticeIndemnityEvent,
    PaternityLeaveEvent,
    PollingDutyEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
#: Roles of who works on a rota of shifts, as the CCNL files name them.
_ON_SHIFTS = frozenset({
    "ciclo_continuo",
    "turno_2x7",
    "turno_3x7",
    "turno_semicontinuo",
})


def _regular_shifts(request: PeriodCalculationRequest) -> bool:
    """Return whether the request states shifts that are not occasional.

    Returns:
        ``True`` with the shifts of the rotation (``Employment.weekly_shifts``,
        ``qualifying_shifts`` or a role of the rota), or with a shift of the run
        that is not said to be occasional.
    """
    roles = request.held_roles & _ON_SHIFTS
    if request.weekly_shifts or request.qualifying_shifts or roles:
        return True
    return any(
        (isinstance(event, ShiftWorkEvent) and event.regular is not False)
        or (isinstance(event, NightShiftEvent) and event.regular is True)
        for event in request.events
    )


def _holds_average(ctx: RunContext) -> bool:
    """Return whether the run pays something on the average.

    Returns:
        ``True`` on the tredicesima or its ratei, on a run that closes the
        employment or pays the permits past their deadline, and with an absence or
        a holiday on a Sunday paid on the normal pay.
    """
    return (
        ctx.run_kind is RunKind.THIRTEENTH
        or ctx.closes_employment
        or any(
            rateo.kind.value == RunKind.THIRTEENTH.value and rateo.accrued > 0
            for rateo in ctx.settlements
        )
        or any(isinstance(event, _HOLDING) for event in ctx.request.events)
        or pays_lapsed_permits(ctx)
        or bool(sunday_holiday(ctx).items)
    )


def presence_average_issue(ctx: RunContext) -> CalculationIssue | None:
    """Report an unstated GPG daily-allowance average when the thirteenth is paid.

    Returns:
        The missing-fact blocker, or ``None`` if this run needs no GPG average.
    """
    request = ctx.request
    work = ctx.contract.ccnl.work_rules
    if (
        request.thirteenth_presence_average is not None
        or work is None
        or work.thirteenth_presence_allowances is None
        or bool(request.held_roles & {"amministrativo", "presenza_amministrativa"})
        or not (
            ctx.run_kind is RunKind.THIRTEENTH
            or any(
                rateo.kind.value == RunKind.THIRTEENTH.value and rateo.accrued > 0
                for rateo in ctx.settlements
            )
        )
    ):
        return None
    known_gpg = any(
        role.startswith("gpg_")
        or role
        in {
            "coordinamento",
            "centrale_bc",
            "radiogeno",
            "rischio_fisso",
            "rischio_strada",
        }
        for role in request.held_roles
    )
    qualification = (
        "the GPG technical-operative role"
        if known_gpg
        else "the worker's GPG technical-operative or administrative role is not stated"
    )
    return CalculationIssue(
        code=f"{PRESENCE_AVERAGE_FACT}_unknown",
        capability="base_salary",
        message=(
            f"{qualification}: the thirteenth holds the annual monthly average "
            "of actual GPG night and risk daily allowances, but none is stated; "
            f"state PeriodFacts.{PRESENCE_AVERAGE_FACT}, zero for none"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=PRESENCE_AVERAGE_FACT,
    )


def shift_average_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing average of the shift premiums of a worker on shifts.

    Returns:
        A missing-fact issue on a run that pays an institute on the normal pay to
        a worker whose shifts are known not to be occasional; else ``None``.
    """
    request = ctx.request
    if (
        request.shift_premium_average is not None
        or not holds_shift_premiums(ctx.contract.ccnl)
        or not _regular_shifts(request)
        or not _holds_average(ctx)
    ):
        return None
    return CalculationIssue(
        code=f"{SHIFT_AVERAGE_FACT}_unknown",
        capability="base_salary",
        message=(
            "the worker is on shifts and the tredicesima, the paid absences, the "
            "holidays on a Sunday and the end of the employment hold the average of "
            "the shift premiums, which is not stated: the run pays none; state "
            f"PeriodFacts.{SHIFT_AVERAGE_FACT}, zero for none"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=SHIFT_AVERAGE_FACT,
    )
