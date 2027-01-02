"""Handler of the sickness of the child of a public employee.

The agreements pay whole some days a year until a birthday of the child
(Comparto Sanità 2022-2024 art. 44 c. 4: "fino al terzo anno di vita del
bambino [...] trenta giorni per ciascun anno, computati complessivamente per
entrambi i genitori, di assenza retribuita").  A leave within them takes
nothing off the month but the allowances the clause does not pay.  Past them
the leave of art. 47 D.Lgs. 151/2001 has no pay, and the credit and life
insurance contributions are still due on the lost pay (INPS circ.
81/2015 par. 1.1, tipi servizio 63 and 64).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.rules import (
    PublicPay,
    excluded_part,
    paid_share,
)
from italian_payroll_engine.absence.insured.public.services import (
    EMPLOYER_PAYS,
    clause_unread,
    post_public_leave,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.window.rules import months_after
from italian_payroll_engine.working_time.handlers import _handle_absence

if TYPE_CHECKING:
    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.absence.insured.public.models import EmployerPaidLeave
    from italian_payroll_engine.absence.insured.public.rules import PublicPayer
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

__all__ = ["CHILD_FACTS_UNKNOWN", "handle_public_absence"]

#: The leave does not say the birth of the child or the days already paid.
CHILD_FACTS_UNKNOWN = "child_sickness_facts_unknown"
_FEATURE = "absence"
_MONTHS = 12


def _facts_issue(fact: str) -> CalculationIssue:
    return CalculationIssue(
        code=CHILD_FACTS_UNKNOWN,
        message=(
            "the agreement pays a number of days a year of the sickness of a "
            "child, up to a birthday: state the birth of the child and "
            "the days of the year already paid to the two parents "
            f"(AbsenceEvent.{fact}); the leave is deducted meanwhile"
        ),
        status=CalculationStatus.INCOMPLETE,
        capability=_FEATURE,
        fact=fact,
        cause=IssueCause.FACT,
    )


def _counted_days(event: AbsenceEvent, clause: EmployerPaidLeave) -> int:
    """Return the days of ``event`` as the clause counts them.

    Returns:
        The calendar days, or the working days of a clause that counts those.

    Raises:
        InvalidInputError: When the clause counts the working days and the
            event does not state them.
    """
    if not clause.working_days:
        return len(event.days)
    if event.working_days is None:
        msg = (
            "AbsenceEvent: the agreement counts the working days of the sickness "
            "of a child: state working_days"
        )
        raise InvalidInputError(
            msg, field="AbsenceEvent.working_days", feature=_FEATURE
        )
    return event.working_days


def _paid_days(event: AbsenceEvent, clause: EmployerPaidLeave, total: int) -> int:
    """Return how many of the ``total`` days of ``event`` the clause pays.

    Returns:
        The days before the birthday and within the days of the year left.

    Raises:
        InvalidInputError: When the birthday falls in a leave counted in
            working days: how many come before it is not known.
    """
    born, before = event.child_born_on, event.child_paid_days_before
    if born is None or before is None:
        return 0
    limit = months_after(born, _MONTHS * (clause.child_age_years or 0))
    young = sum(day < limit for day in event.days)
    left = max((clause.max_days or 0) - before, 0)
    if not clause.working_days:
        return min(young, left)
    if left and 0 < young < len(event.days):
        msg = (
            f"AbsenceEvent: the agreement pays the days before {limit}; state "
            "those from it as an absence of their own"
        )
        raise InvalidInputError(msg, field="AbsenceEvent.end_date", feature=_FEATURE)
    return min(total, left) if young else 0


def _unpaid(
    event: AbsenceEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    clause: EmployerPaidLeave,
) -> EventEffect:
    """Return the effect of days of leave without pay.

    The day loses the whole pay of the month, not the base of a strike: the
    leave is of whole days, whatever the hours the absence states.

    Returns:
        The deduction, with an issue for each fact that could make it paid.
    """
    if terms.pay is None:
        return no_quota(_FEATURE)
    span = (event.days[0], event.days[-1])
    units, deduction = terms.pay.taken(*span)
    pay = PublicPay(
        units,
        deduction,
        Decimal(0),
        Decimal(len(event.days)),
        outside_tfs=deduction,
        figurative=deduction,
    )
    source = clause.provenance.location
    effect = post_public_leave(_FEATURE, pay, span, source, terms, ctx)
    effect.issues += [
        _facts_issue(name)
        for name in ("child_born_on", "child_paid_days_before")
        if getattr(event, name) is None
    ]
    return effect


def _without_allowances(
    event: AbsenceEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    clause: EmployerPaidLeave,
) -> EventEffect | None:
    """Return the effect of paid days that leave some allowances out.

    Returns:
        The deduction and what the administration pays of it; ``None`` for a
        worker without those allowances, who loses nothing.
    """
    if clause.not_paid is None:
        return None
    if terms.pay is None:
        return no_quota(_FEATURE)
    if not excluded_part(terms.pay, clause):
        return None
    span = (event.days[0], event.days[-1])
    units, deduction = terms.pay.taken(*span)
    paid = money(deduction * paid_share(terms.pay, clause))
    pay = PublicPay(units, deduction, paid, Decimal(len(event.days)))
    return post_public_leave(
        _FEATURE, pay, span, clause.provenance.location, terms, ctx
    )


def handle_public_absence(
    event: AbsenceEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    payer: PublicPayer,
) -> EventEffect:
    """Pay or deduct the sickness of a child; any other absence is deducted.

    Returns:
        The decision alone for days the administration pays whole, their
        deduction and pay when an allowance is not paid, their deduction
        otherwise; that of :func:`._handle_absence` for another
        absence and for a rate the caller states.

    Raises:
        InvalidInputError: When the clause pays only a part of the days: the
            days past it are a leave of their own; or when it counts working
            days and the event does not state them.
    """
    if event.reason != PublicLeave.CHILD_SICKNESS or event.hourly_rate is not None:
        return _handle_absence(event, ctx)
    clause = payer.clause(PublicLeave.CHILD_SICKNESS)
    if clause is None:
        return clause_unread(_FEATURE)
    total = _counted_days(event, clause)
    paid = _paid_days(event, clause, total)
    if paid and paid < total:
        msg = (
            f"AbsenceEvent: the agreement pays {paid} of the {total} "
            "days of the sickness of the child; state the others as an absence "
            "of their own"
        )
        raise InvalidInputError(msg, field="AbsenceEvent.end_date", feature=_FEATURE)
    if not paid:
        return _unpaid(event, ctx, terms, clause)
    less = _without_allowances(event, ctx, terms, clause)
    if less is not None:
        return less
    return EventEffect(
        decisions=[
            CalculationDecision(
                capability=_FEATURE,
                status=CalculationStatus.FINAL,
                reason_code=EMPLOYER_PAYS,
                rule=f"{terms.rule}.employer_paid",
                rule_version=terms.rule_version,
                inputs={
                    "first_day": event.days[0].isoformat(),
                    "last_day": event.days[-1].isoformat(),
                    "days_paid": Decimal(paid),
                },
                source=clause.provenance.location,
                amount=Decimal(0),
            )
        ]
    )
