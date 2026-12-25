"""Minimum INPS base of the run of a context, and its issue.

The rule and its reading are in
:mod:`~ccnl_engine.contribution.minimum_base.rules`; this module reads from
the run what it pays of its month.  A run whose base is below a minimum the
bundle cannot fix computes its contributions on the actual base, and its
INPS decisions and an incomplete issue say that they are undetermined.  An
extra month paid on its own leaves a notice on its run, and on the ordinary
run of the month when that was raised to the minimum: no source says for
every employee whether the extra month counts toward it.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.contribution.minimum_base.models import MonthPosition
from ccnl_engine.contribution.minimum_base.results import MinimumBaseReason
from ccnl_engine.contribution.minimum_base.rules import resolve_minimum_base
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.employment.inputs import Apprentice
from ccnl_engine.event.facade import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    SickLeaveEvent,
    SicknessEpisode,
    WeatherStopEvent,
    WorkInjuryEvent,
)
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.contribution.minimum_base.results import MinimumBase
    from ccnl_engine.employment.fact.inputs import WeeklyHours
    from ccnl_engine.period.context.services import RunContext

__all__ = [
    "EXTRA_MONTH_CODE",
    "ISSUE_CODE",
    "extra_month_issue",
    "minimum_base_issue",
    "run_minimum_base",
]

#: Code of the issue of a run whose minimum INPS base is undetermined.
ISSUE_CODE = "inps_minimum_base_undetermined"
#: Code of the notice on an extra month and the minimum of its month.
EXTRA_MONTH_CODE = "inps_minimum_base_extra_month"
_LEGAL_BASIS = "D.L. 463/1983 art. 7 c. 1; D.Lgs. 81/2015 art. 11 c. 1"
#: Kinds of run that may post the monthly pay of their month.
_PAYING_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_EXTRA_MONTHS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})
_REDUCING_EVENTS = (
    AbsenceEvent,
    SickLeaveEvent,
    SicknessEpisode,
    MaternityLeaveEvent,
    DisabilityPermitEvent,
    NursingRestEvent,
    HourlyParentalLeaveEvent,
    ExtraordinaryLeaveEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    GenderViolenceLeaveEvent,
    MilitaryRecallEvent,
    WeatherStopEvent,
    WorkInjuryEvent,
)
#: Fact each undetermined reason misses: the category the sector's minimum
#: depends on, the days of presence of a worker paid by the day.
_FACTS = {
    MinimumBaseReason.CATEGORY_UNKNOWN: "category",
    MinimumBaseReason.PRESENCE_DAYS_UNKNOWN: "presence_days",
}
#: Both readings of an extra month, and where the second one comes from.
_READINGS = (
    "no source found says for every employee whether an extra month paid on "
    "its own counts toward the minimum of the month it is paid in: the "
    "amounts shown keep it apart; INPS circ. 196/1995, written for the Fondo "
    "Volo only, counts it there"
)


def _hours(fact: WeeklyHours | None) -> Decimal | None:
    return None if fact is None else fact.value


def _indemnified(ctx: RunContext) -> bool:
    """Return whether every employed day of the month has figurative cover.

    Returns:
        ``True`` when a maternity leave, a parental leave (art. 35 cc. 1-2
        D.Lgs. 151/2001: its days are covered by figurative contributions,
        indemnified or not), an extraordinary leave (art. 42 c. 5-ter), or
        the inability after a work injury of an earlier day, spans the
        employed days of the month.
    """
    year, month = ctx.cp.year, ctx.cp.month
    first, last = ctx.proration.span or (
        date(year, month, 1),
        date(year, month, calendar.monthrange(year, month)[1]),
    )
    for event in ctx.request.events:
        if isinstance(
            event, (MaternityLeaveEvent, ParentalLeaveEvent, ExtraordinaryLeaveEvent)
        ):
            start = event.started_on
        elif isinstance(event, WorkInjuryEvent):
            start = event.injury_on + timedelta(days=1)
        else:
            continue
        if start <= first and event.ended_on >= last:
            return True
    return False


def _position(ctx: RunContext) -> MonthPosition:
    """Return what the run of ``ctx`` pays of its month.

    Returns:
        The position of the run: whether it posts the monthly pay of a
        fully employed month, and the worker facts the minimum reads.
    """
    request, proration = ctx.request, ctx.proration
    return MonthPosition(
        month_pay=ctx.regular_gross,
        adds_to_month=(
            ctx.run_kind not in _PAYING_KINDS
            or proration.posted_by is not None
            or bool(request.extra_month_settlements)
        ),
        extra_month=ctx.run_kind in _EXTRA_MONTHS,
        span=proration.span,
        absence=any(isinstance(e, _REDUCING_EVENTS) for e in request.events),
        hourly=proration.hourly is not None,
        presence_days=request.presence_days,
        apprentice=isinstance(request.contract_type, Apprentice),
        category=ctx.worker_category,
        weekly_hours=_hours(request.weekly_hours),
        full_time_weekly_hours=_hours(request.full_time_weekly_hours),
        worked=not proration.idle
        and not (proration.hourly is not None and proration.hourly.nothing_due),
        indemnified=_indemnified(ctx),
    )


def run_minimum_base(ctx: RunContext, event_inps_base: Decimal) -> MinimumBase | None:
    """Return the minimum INPS base of the run of ``ctx``.

    Args:
        ctx: Context of the run.
        event_inps_base: INPS base of the events of the run.

    Returns:
        The minimum of the pay chain and events of the run, ``None`` when
        its INPS rules carry no minimum (domestic work).
    """
    inps = ctx.contract.year_rules.inps
    if inps is None or inps.minimum_base is None:
        return None
    return resolve_minimum_base(
        inps.minimum_base, ctx.monthly_gross + event_inps_base, _position(ctx)
    )


def minimum_base_issue(minimum: MinimumBase | None) -> CalculationIssue | None:
    """Return the incomplete issue of an undetermined minimum base.

    Returns:
        An incomplete issue naming the reason, and the ``category`` fact
        when a lower minimum of a category the request leaves open may
        apply;
        ``None`` when the minimum is determined or not modelled.
    """
    if minimum is None or not minimum.undetermined:
        return None
    fact = _FACTS.get(minimum.reason)
    return CalculationIssue(
        code=ISSUE_CODE,
        capability="inps_employee",
        message=(
            f"the INPS base {minimum.actual} is below the minimum of up to "
            f"{minimum.bound} the month can have ({_LEGAL_BASIS}) and the "
            f"minimum cannot be fixed ({minimum.reason.value}): the "
            "contributions are undetermined, the amounts shown are computed "
            "on the actual base"
        ),
        status=CalculationStatus.INCOMPLETE,
        source=minimum.source,
        fact=fact,
        cause=IssueCause.RULE,
    )


def _pays_extra_month(ctx: RunContext) -> bool:
    """Return whether an extra month is paid apart in the month of the run.

    Returns:
        ``True`` when the withholding schedule of the tax year plans a
        thirteenth or a fourteenth of the run's month.
    """
    month = (ctx.cp.year, ctx.cp.month)
    runs = (slot.payment.run_id for slot in ctx.withholding_schedule.slots)
    return any(r.kind in _EXTRA_MONTHS and (r.year, r.month) == month for r in runs)


def extra_month_issue(
    ctx: RunContext, minimum: MinimumBase | None
) -> CalculationIssue | None:
    """Return the notice on an extra month and the minimum of its month.

    Args:
        ctx: Context of the run.
        minimum: Minimum INPS base of the run.

    Returns:
        A provisional notice, which does not block, on the run of an extra
        month of a worker paid less than the minimum, and on the ordinary
        run raised to the minimum in the month the extra month is paid in;
        ``None`` on any other run.
    """
    if minimum is None:
        return None
    if minimum.reason is MinimumBaseReason.EXTRA_MONTH:
        effect = (
            f"the INPS base {minimum.actual} is the pay of the extra month, "
            f"not raised to a minimum ({_LEGAL_BASIS}); in both readings the "
            "base of this run is the same"
        )
    elif minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM and _pays_extra_month(
        ctx
    ):
        effect = (
            f"the INPS base {minimum.actual} is raised by "
            f"{minimum.base - minimum.actual} to the minimum {minimum.base} "
            f"({_LEGAL_BASIS}) and an extra month is paid in the same month; "
            "if it counts toward the minimum, all or part of the raise is "
            "not due"
        )
    else:
        return None
    return CalculationIssue(
        code=EXTRA_MONTH_CODE,
        capability="inps_employee",
        message=f"{effect}: {_READINGS}",
        status=CalculationStatus.PROVISIONAL,
        source=minimum.source,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
