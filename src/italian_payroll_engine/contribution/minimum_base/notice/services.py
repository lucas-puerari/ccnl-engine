"""Issue and notices on the minimum INPS base of a run.

A minimum the bundle cannot fix blocks the run and says why.  Two notices do
not block: the days or the hours counted in a month not paid in full, and the
pay a run gives beside its month (an extra month, its ratei, the leave left),
which no source counts toward the minimum for every employee.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.minimum_base.results import MinimumBase
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "DAYS_CODE",
    "EXTRA_MONTH_CODE",
    "ISSUE_CODE",
    "minimum_base_issues",
]

#: Code of the issue of a run whose minimum INPS base is undetermined.
ISSUE_CODE = "inps_minimum_base_undetermined"
#: Code of the notice on an extra month and the minimum of its month.
EXTRA_MONTH_CODE = "inps_minimum_base_extra_month"
#: Code of the notice on the days counted in a month not paid in full.
DAYS_CODE = "inps_minimum_base_days"
_LEGAL_BASIS = "D.L. 463/1983 art. 7 c. 1; D.Lgs. 81/2015 art. 11 c. 1"
_EXTRA_MONTHS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})
#: Fact each undetermined reason misses: the category the sector's minimum
#: depends on, the days of presence of a worker paid by the day, the days of
#: the week an absence is counted on.
_FACTS = {
    MinimumBaseReason.CATEGORY_UNKNOWN: "category",
    MinimumBaseReason.PRESENCE_DAYS_UNKNOWN: "presence_days",
    MinimumBaseReason.WEEK_DAYS_UNKNOWN: "full_time_week_days",
}
#: Why the minimum of the month cannot be fixed.
_CAUSES = {
    MinimumBaseReason.CATEGORY_UNKNOWN: (
        "a category of the sector has a lower minimum and the worker's is not stated"
    ),
    MinimumBaseReason.PRESENCE_DAYS_UNKNOWN: (
        "the minimum is counted on the days of presence, not stated"
    ),
    MinimumBaseReason.PARTIAL_MONTH: (
        "the hours to pay a part-timer in a month begun or ended have two counts"
    ),
    MinimumBaseReason.ABSENCE_IN_MONTH: (
        "an absence is paid in part, or does not say which whole days it takes "
        "or who pays them"
    ),
    MinimumBaseReason.WEEK_PARTLY_ABSENT: (
        "the days of absence of a week of five or less count one day each or "
        "their share of six"
    ),
    MinimumBaseReason.WEEK_DAYS_UNKNOWN: (
        "an absence has a Saturday, or the hours of a day of a week of six, and "
        "the days of the week are not stated (Employment.full_time_week_days)"
    ),
    MinimumBaseReason.MONTH_PAY_UNKNOWN: "the pay of the month is not known",
    MinimumBaseReason.DAYS_PAID_BY_NOBODY: (
        "neither an insurer nor the employer pays some days of a sickness or a "
        "leave, and no source says how they count"
    ),
    MinimumBaseReason.PAID_BY_THE_HOUR: (
        "the days to pay of a worker paid by the hour are not known"
    ),
    MinimumBaseReason.PAY_ADDED_TO_MONTH: (
        "the run adds pay to a month another run paid"
    ),
    MinimumBaseReason.MONTHLY_DAYS_UNSOURCED: (
        "no source gives the days of a full month in the sector"
    ),
    MinimumBaseReason.HOURLY_MINIMUM_UNSOURCED: (
        "INPS publishes no hourly minimum for the full-time week of the CCNL"
    ),
}
#: Both readings of an extra month, and where the second one comes from.
_READINGS = (
    "no source found says for every employee whether an extra month paid on "
    "its own counts toward the minimum of the month it is paid in: the "
    "amounts shown keep it apart; INPS circ. 196/1995, written for the Fondo "
    "Volo only, counts it there"
)
_END_READINGS = (
    "no source found says for every employee whether the ratei of the extra "
    "months, the leave left and the notice count toward the minimum of the "
    "month they are paid in: the amounts shown keep them apart, as an extra "
    "month paid on its own; INPS circ. 196/1995, written for the Fondo Volo "
    "only, counts an extra month there"
)
#: Our reading of the days of a month not paid in full.
_DAYS_READING = (
    "six days a week from Monday to Saturday in a month begun or ended, at "
    "most 26; 26 less one for each day of unpaid absence and six for a whole "
    "week; for a part time the hours of the month less those absent; INPS "
    "gives no example of it: read in INAIL circ. 25/2026 p. 7 and in the "
    "UniEmens technical document pp. 55-56"
)


def _bases(minimum: MinimumBase) -> str:
    """Return the base each possible count of the days gives.

    Returns:
        The days and the base of each, empty when the counts are not known.
    """
    bases = " or ".join(f"{base} on {days} days" for days, base in minimum.counts)
    return f": the base is {bases}" if bases else ""


def _cause(ctx: RunContext, minimum: MinimumBase) -> str:
    """Return why the minimum of the month cannot be fixed.

    Returns:
        The cause of its reason; for contributions above the pay the amounts,
        with what each ``hourly_rate`` the caller states takes off the pay.
    """
    if minimum.above_pay is None:
        return _CAUSES[minimum.reason]
    base, employee = minimum.above_pay
    rates = "".join(
        f"; AbsenceEvent.hourly_rate {event.hourly_rate} on {event.event_date} "
        f"takes {money(event.hourly_rate * event.hours)} for {event.hours} hours"
        for event in ctx.request.events
        if isinstance(event, AbsenceEvent) and event.hourly_rate is not None
    )
    return (
        f"on the base of {base} the contributions of the worker are {employee}, "
        f"more than the pay {minimum.actual}{rates}"
    )


def _undetermined(ctx: RunContext, minimum: MinimumBase) -> CalculationIssue:
    """Return the incomplete issue of an undetermined minimum base.

    Returns:
        An incomplete issue naming the reason, and the fact it misses when
        the request can state it.
    """
    return CalculationIssue(
        code=ISSUE_CODE,
        capability="inps_employee",
        message=(
            f"the pay of the month {minimum.compared} is below the minimum of up "
            f"to {minimum.bound} the month can have ({_LEGAL_BASIS}) and the "
            f"minimum cannot be fixed ({minimum.reason.value}): "
            f"{_cause(ctx, minimum)}{_bases(minimum)}; the contributions are "
            "undetermined, the "
            f"amounts shown are computed on the actual base {minimum.actual}"
        ),
        status=CalculationStatus.INCOMPLETE,
        source=minimum.source,
        fact=_FACTS.get(minimum.reason),
        cause=IssueCause.RULE,
    )


def _notice(code: str, message: str, minimum: MinimumBase) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability="inps_employee",
        message=message,
        status=CalculationStatus.PROVISIONAL,
        source=minimum.source,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _days_notice(minimum: MinimumBase) -> CalculationIssue | None:
    """Return the notice on the days counted in a month not paid in full.

    Returns:
        The days, or the hours of a part time, and the base they give;
        ``None`` in any other month.
    """
    if minimum.days is None and minimum.hours is None:
        return None
    counted = (
        f"{minimum.hours} hours" if minimum.days is None else f"{minimum.days} days"
    )
    message = (
        f"the month is not paid in full: its minimum INPS base is counted on "
        f"{counted} ({_LEGAL_BASIS}) and the base is {minimum.base}; our reading: "
        f"{_DAYS_READING}"
    )
    return _notice(DAYS_CODE, message, minimum)


def _pays_extra_month(ctx: RunContext) -> bool:
    """Return whether an extra month is paid apart in the month of the run.

    Returns:
        ``True`` when the withholding schedule of the tax year plans a
        thirteenth or a fourteenth of the run's month.
    """
    month = (ctx.cp.year, ctx.cp.month)
    runs = (slot.payment.run_id for slot in ctx.withholding_schedule.slots)
    return any(r.kind in _EXTRA_MONTHS and (r.year, r.month) == month for r in runs)


def _extra_month_notice(
    ctx: RunContext, minimum: MinimumBase
) -> CalculationIssue | None:
    """Return the notice on the pay beside the month and its minimum.

    Args:
        ctx: Context of the run.
        minimum: Minimum INPS base of the run.

    Returns:
        A provisional notice, which does not block, on the run of an extra
        month of a worker paid less than the minimum, and on the ordinary
        run raised to the minimum in the month an extra month, its ratei or
        the leave left are paid in; ``None`` on any other run.
    """
    end = minimum.end_pay
    if minimum.reason is MinimumBaseReason.EXTRA_MONTH:
        effect = (
            f"the INPS base {minimum.actual} is the pay of the "
            f"{'end of the employment' if end else 'extra month'}, "
            f"not raised to a minimum ({_LEGAL_BASIS}); in both readings the "
            "base of this run is the same"
        )
    elif minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM and (
        end or _pays_extra_month(ctx)
    ):
        if end:
            paid = f"{end} of ratei, leave or notice are paid on top of it"
            other = max(minimum.actual, minimum.base - end)
            counted = "they count"
            then = f"the base is {other} instead of {minimum.base}"
        else:
            paid = "an extra month is paid in the same month"
            counted = "it counts"
            then = "all or part of the raise is not due"
        effect = (
            f"the INPS base {minimum.actual - end} is raised by "
            f"{minimum.base - minimum.actual} to the minimum {minimum.base - end} "
            f"({_LEGAL_BASIS}) and {paid}; "
            f"if {counted} toward the minimum, {then}"
        )
    else:
        return None
    readings = _END_READINGS if end else _READINGS
    return _notice(EXTRA_MONTH_CODE, f"{effect}: {readings}", minimum)


def minimum_base_issues(
    ctx: RunContext, minimum: MinimumBase | None
) -> tuple[CalculationIssue, ...]:
    """Return the issue and the notices on the minimum INPS base of a run.

    Returns:
        The blocking issue of an undetermined minimum alone; else the
        notices that apply; empty when no minimum is modelled.
    """
    if minimum is None:
        return ()
    if minimum.undetermined:
        return (_undetermined(ctx, minimum),)
    notices = (_days_notice(minimum), _extra_month_notice(ctx, minimum))
    return tuple(notice for notice in notices if notice is not None)
