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

from italian_payroll_engine.absence.criminal.rules import REASON, applicable_rule
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.named.vacation.rules import (
    without_hospital_vacation,
)
from italian_payroll_engine.absence.paid.models import paid_share
from italian_payroll_engine.absence.policies import (
    FEATURE,
    FIELD,
    pay_divided,
    stated_rules,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.absence.paid.models import AbsenceReason
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "LEAVE_IN_SENIORITY",
    "leave_seniority_issue",
    "paid_share_of",
    "service_lost",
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
    """Return whether a named unpaid leave preserves the TFR base.

    Returns:
        ``True`` for an absence reason with ``tfr_accrues``.
    """
    work = None if ccnl is None else ccnl.work_rules
    rules = None if work is None else work.absence_rules
    if rules is None or not isinstance(event, AbsenceEvent):
        return False
    return any(r.reason == event.reason and r.tfr_accrues for r in rules.reasons)


def _approved_leave(event: AbsenceEvent, months: int) -> AbsenceEvent:
    """Set full unpaid treatment for an approved leave within its calendar cap.

    Returns:
        The approved event marked as entirely unpaid.

    Raises:
        InvalidInputError: When the dates or the stated pay contradict the leave.
    """
    if (event.end_date or event.event_date) >= day_after_months(
        event.event_date, months
    ):
        msg = f"Approved leave {event.reason!r} cannot exceed {months} calendar months"
        raise InvalidInputError(msg, field="AbsenceEvent.end_date", feature="absence")
    if event.no_pay_due is False:
        msg = f"Approved leave {event.reason!r} is unpaid"
        raise InvalidInputError(msg, field="AbsenceEvent.no_pay_due", feature="absence")
    return replace(event, no_pay_due=True)


def _suspended_leave(event: AbsenceEvent, clause: AbsenceReason) -> AbsenceEvent:
    """Apply the clause governing a named suspension.

    Returns:
        The event with accrual suspended and any required unpaid treatment.

    Raises:
        InvalidInputError: When the caller states that the absence accrues.
    """
    if event.suspends_accrual is False:
        path = "AbsenceEvent.suspends_accrual"
        msg = (
            f"{path} is False for the leave {event.reason!r}, which the CCNL "
            "keeps out of the seniority: leave it out or state True"
        )
        raise InvalidInputError(msg, field=path, feature="absence")
    months = clause.approved_leave_months
    leave = event if months is None else _approved_leave(event, months)
    return replace(leave, suspends_accrual=True)


def with_named_leaves(
    events: Iterable[WorkEvent], ccnl: CCNL, level_code: str | None = None
) -> tuple[WorkEvent, ...]:
    """Return ``events`` with the leaves the CCNL names suspending the accrual.

    Returns:
        The events, ``suspends_accrual`` filled where the caller left it out.
    """
    work = ccnl.work_rules
    rules = None if work is None else work.absence_rules
    named: list[WorkEvent] = []
    for event in without_hospital_vacation(tuple(events), rules):
        if (
            isinstance(event, AbsenceEvent)
            and event.reason == REASON
            and applicable_rule(ccnl, level_code) is not None
        ):
            named.append(
                replace(
                    event,
                    suspends_accrual=False
                    if event.suspends_accrual is None
                    else event.suspends_accrual,
                    no_pay_due=False if event.no_pay_due is None else event.no_pay_due,
                )
            )
            continue
        clause = suspending_leave(ccnl, event)
        if clause is None or not isinstance(event, AbsenceEvent):
            named.append(event)
            continue
        named.append(_suspended_leave(event, clause))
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
        if request.seniority is None or end.day == last or clause.retains_seniority:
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


def service_lost(event: AbsenceEvent, terms: HourlyTerms) -> tuple[str, ...]:
    """Return the allowances that a whole day of ``event`` alone does not earn.

    Returns:
        ``AbsenceRules.service_prorated_allowances`` for a whole working day of a
        reason with ``PaidShare.service_needed``; empty for any other absence.
    """
    rules = stated_rules(terms)
    if rules is None or event.working_days is None:
        return ()
    paid = paid_share(rules.reasons, event.reason, event.event_date)
    if paid is None or not paid.service_needed:
        return ()
    return rules.service_prorated_allowances


def paid_share_of(event: AbsenceEvent, terms: HourlyTerms) -> Decimal:
    """Return the share of the pay of ``event`` the CCNL makes the employer pay.

    Returns:
        The share of its reason (``AbsenceRules.reasons``), zero for an
        absence the CCNL does not pay; a share of some elements alone, as
        the part of the whole pay the absence deducts.  A whole day without
        the service an allowance needs pays the other elements.
    """
    rules, day = stated_rules(terms), event.event_date
    paid = None if rules is None else paid_share(rules.reasons, event.reason, day)
    if rules is None or paid is None:
        return Decimal(0)
    lost = service_lost(event, terms)
    if lost:
        whole = pay_divided(event, terms, rules)
        return whole.without(lost).monthly / whole.monthly
    if paid.base is None:
        return paid.share
    part = terms.base(day, FIELD, FEATURE, paid.base)
    return paid.share * part.monthly / pay_divided(event, terms, rules).monthly


def unpaid_part(event: AbsenceEvent, terms: HourlyTerms, rate: Decimal) -> AbsenceEvent:
    """Return ``event`` deducting ``rate`` less the share the CCNL pays.

    Returns:
        The event with its hourly deduction at ``rate`` times one less the
        share of its reason (``AbsenceRules.reasons``), ``rate`` itself
        for an absence the CCNL does not pay.
    """
    return replace(event, hourly_rate=rate * (1 - paid_share_of(event, terms)))
