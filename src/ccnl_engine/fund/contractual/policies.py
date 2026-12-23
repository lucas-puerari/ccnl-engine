"""Whether a worker owes the contractual contribution of the CCNL.

The length of a fixed term (CNCE vademecum on Prevedi: "superiore a tre
mesi"), the contract of a worker not enrolled voluntarily (Previambiente
art. 65 c. 11: "dipendenti a tempo indeterminato, anche apprendisti") and
the calendar days worked in the month.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.employment.inputs import FixedTerm
from ccnl_engine.event.facade import AbsenceEvent, SicknessEpisode
from ccnl_engine.pension_fund.inputs import PensionFundEnrolment

if TYPE_CHECKING:
    from ccnl_engine.fund.models import (
        ContractualFundContribution,
    )
    from ccnl_engine.period.context.services import RunContext

__all__ = [
    "contributing",
    "falls_short",
    "not_permanent",
    "short_fixed_term",
    "worked_days",
]

_DAY = timedelta(days=1)


def contributing(enrolment: object) -> bool:
    """Return whether the worker contributes to the fund voluntarily.

    A worker who confers the TFR alone adheres without contributing:
    Previambiente art. 65 c. 12 owes the contractual contribution of c. 11
    "anche [...] ai lavoratori che aderiscono al Fondo a seguito di
    conferimento, ancorché in forma tacita, del solo TFR".

    Returns:
        True for an enrolment with an employee rate above zero.
    """
    return isinstance(enrolment, PensionFundEnrolment) and not enrolment.tfr_only


def not_permanent(spec: ContractualFundContribution, ctx: RunContext) -> bool:
    """Return whether a fixed term not enrolled owes nothing under the clause.

    Returns:
        True when the clause covers the permanent contracts alone, the
        worker has a fixed term and is not enrolled voluntarily.
    """
    request = ctx.request
    return (
        spec.permanent_only
        and isinstance(request.contract_type, FixedTerm)
        and not contributing(request.pension_fund)
    )


def short_fixed_term(spec: ContractualFundContribution, ctx: RunContext) -> bool:
    """Return whether a fixed term too short for the clause owes nothing.

    A worker enrolled voluntarily owes it whatever the length; a fixed term
    without a stated end has not ended (``EmploymentPeriod.ended_on``).

    Returns:
        True when the fixed term lasts no more than the minimum months.
    """
    request = ctx.request
    period = request.employment_period
    if (
        spec.minimum_fixed_term_months is None
        or not isinstance(request.contract_type, FixedTerm)
        or isinstance(request.pension_fund, PensionFundEnrolment)
        or period is None
        or period.ended_on is None
    ):
        return False
    months = spec.minimum_fixed_term_months
    return falls_short(period.started_on, period.ended_on, months, over=True)


def falls_short(start: date, end: date, months: int, *, over: bool) -> bool:
    """Return whether an employment is too short for a clause of ``months``.

    ``end`` is the last day of work, so 1 January to 31 December is twelve
    months.  The months are those of the calendar (art. 2963 c.c.): a month
    without the day before that of the start ends on its last day, 31
    January to 28 February being one month.

    Args:
        start: First day of the employment.
        end: Its last day.
        months: Whole months of the clause.
        over: Whether the clause asks for more than ``months`` ("superiore
            a"), against at least as many ("pari o superiore a", "almeno").

    Returns:
        True when the employment does not reach ``months`` or, under a
        clause of more than ``months``, does not exceed them.
    """
    years, month = divmod(start.month - 1 + months, 12)
    first = date(start.year + years, month + 1, 1)
    following = date(first.year + first.month // 12, first.month % 12 + 1, 1)
    last = min(first + timedelta(days=start.day - 1), following) - _DAY
    return end <= last if over else end < last


def worked_days(ctx: RunContext) -> int:
    """Return the calendar days worked in the month of the run.

    The days of employment in the month, less the sick days and the days of
    an absence without any pay (CNCE vademecum: "non si considerano utili
    [...] le giornate di assenza per malattia [...] e aspettativa non
    retribuita").

    Returns:
        The number of days.
    """
    month = ctx.request.period_id
    first = date(month.year, month.month, 1)
    last = date(month.year + month.month // 12, month.month % 12 + 1, 1) - _DAY
    span = ctx.proration.span or (first, last)
    days = {span[0] + _DAY * n for n in range((span[1] - span[0]).days + 1)}
    for event in ctx.request.events:
        if isinstance(event, SicknessEpisode):
            count = (event.ended_on - event.started_on).days + 1
            days -= {event.started_on + _DAY * n for n in range(count)}
        elif isinstance(event, AbsenceEvent) and event.no_pay_due:
            days -= set(event.days)
    return len(days)
