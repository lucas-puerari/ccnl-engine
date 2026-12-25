"""The absences a CCNL names: paid in part, or out of the seniority.

Autoscuole art. 23 F c. 3: "Durante tale periodo non decorrerà retribuzione,
né si avrà decorrenza di anzianità di servizio per alcun istituto di legge e/o
di contratto".  An ``AbsenceEvent`` of the reason of such a clause
(``AbsenceRules.reasons``) suspends the accrual without the caller saying so.
The seniority of the worker is a fact of the caller, which the run ages: the
run that sees the leave end asks for it without the leave.
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.absence.paid import paid_share
from ccnl_engine.absence.policies import (
    FEATURE,
    FIELD,
    pay_divided,
    stated_rules,
)
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus, IssueCause
from ccnl_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.absence.paid import AbsenceReason
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.event.types import WorkEvent
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "LEAVE_IN_SENIORITY",
    "deducted_reason_path",
    "leave_seniority_issue",
    "paid_share_of",
    "suspending_leave",
    "tfr_goes_on",
    "unpaid_part",
    "with_named_leaves",
]

#: Notice of a leave the seniority stated may still count.
LEAVE_IN_SENIORITY = "leave_in_seniority"


def suspending_leave(ccnl: CCNL | None, event: object) -> AbsenceReason | None:
    """Return the clause of the CCNL that keeps ``event`` out of the seniority.

    Returns:
        The clause, ``None`` for another event or reason.
    """
    work = None if ccnl is None else ccnl.work_rules
    rules = None if work is None else work.absence_rules
    if rules is None or not isinstance(event, AbsenceEvent):
        return None
    return next(
        (r for r in rules.reasons if r.suspends_accrual and r.reason == event.reason),
        None,
    )


def tfr_goes_on(ccnl: CCNL | None, event: object) -> bool:
    """Return whether ``event`` is a leave whose months count for the TFR alone.

    Returns:
        ``True`` for a named leave with ``tfr_accrues``.
    """
    leave = suspending_leave(ccnl, event)
    return leave is not None and leave.tfr_accrues


def with_named_leaves(events: Iterable[WorkEvent], ccnl: CCNL) -> tuple[WorkEvent, ...]:
    """Return ``events`` with the leaves the CCNL names suspending the accrual.

    Returns:
        The events, ``suspends_accrual`` filled where the caller left it out.

    Raises:
        InvalidInputError: When the caller says such a leave accrues.
    """
    named: list[WorkEvent] = []
    for event in events:
        if suspending_leave(ccnl, event) is None or not isinstance(event, AbsenceEvent):
            named.append(event)
            continue
        if event.suspends_accrual is False:
            path = "AbsenceEvent.suspends_accrual"
            msg = (
                f"{path} is False for the leave {event.reason!r}, which the CCNL "
                "keeps out of the seniority: leave it out or state True"
            )
            raise InvalidInputError(msg, field=path, feature="absence")
        named.append(replace(event, suspends_accrual=True))
    return tuple(named)


def leave_seniority_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice that a leave ended and the seniority may count it.

    A leave stated to the last day of the month may go on in the next one:
    it gives no notice.

    Returns:
        A notice that does not block when a leave the CCNL keeps out of the
        seniority ends before the last day of the month of the run and
        ``Employment.seniority`` is stated; ``None`` otherwise.
    """
    request = ctx.request
    month = request.period_id
    last = calendar.monthrange(month.year, month.month)[1]
    for event in request.events:
        clause = suspending_leave(ctx.contract.ccnl, event)
        if clause is None or not isinstance(event, AbsenceEvent):
            continue
        end = event.days[-1]
        if request.seniority is None or end.day == last:
            continue
        counted = "increments" if clause.tfr_accrues else "increments and the notice"
        return CalculationIssue(
            code=LEAVE_IN_SENIORITY,
            capability="seniority",
            message=(
                f"the leave {event.reason!r} ended on {end} is out of the "
                "seniority: state Employment.seniority without its months, or "
                f"the {counted} count them"
            ),
            status=CalculationStatus.PROVISIONAL,
            source=clause.provenance.location,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
    return None


def paid_share_of(event: AbsenceEvent, terms: HourlyTerms) -> Decimal:
    """Return the share of the pay of ``event`` the CCNL makes the employer pay.

    Returns:
        The share of its reason (``AbsenceRules.reasons``), zero for an
        absence the CCNL does not pay; a share of some elements alone, as
        the part of the whole pay the absence deducts.
    """
    rules, day = stated_rules(terms), event.event_date
    paid = None if rules is None else paid_share(rules.reasons, event.reason, day)
    if rules is None or paid is None:
        return Decimal(0)
    if paid.base is None:
        return paid.share
    part = terms.base(day, FIELD, FEATURE, paid.base)
    return paid.share * part.monthly / pay_divided(event, terms, rules).monthly


def deducted_reason_path(event: AbsenceEvent, terms: HourlyTerms) -> tuple[str, ...]:
    """Return the path of an absence deducted although it states its reason.

    A CCNL that pays the absences of a reason in full, which no
    ``AbsenceRules.reasons`` can say yet, declares the path as a limitation
    (Comparto Sanità art. 44 c. 4: the sickness of a child).

    Returns:
        ``<ccnl_id>/<reason>_deducted`` for a stated reason without a share
        of its own; nothing for the other absences.
    """
    if terms.ccnl is None or event.reason is None or paid_share_of(event, terms):
        return ()
    return (f"{terms.ccnl.meta.ccnl_id}/{event.reason}_deducted",)


def unpaid_part(event: AbsenceEvent, terms: HourlyTerms, rate: Decimal) -> AbsenceEvent:
    """Return ``event`` deducting ``rate`` less the share the CCNL pays.

    Returns:
        The event with its hourly deduction at ``rate`` times one less the
        share of its reason (``AbsenceRules.reasons``), ``rate`` itself
        for an absence the CCNL does not pay.
    """
    return replace(event, hourly_rate=rate * (1 - paid_share_of(event, terms)))
