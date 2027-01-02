"""Handlers of the leaves a public administration pays itself.

``by_payer`` sends a leave here when the employer is a public administration,
and to the handler of the INPS indemnity otherwise.  Every leave deducts its
days as in the private sector and pays back the share its clause says of the
same pay (:mod:`.rules`), so a leave paid whole leaves the month as it was.
A leave without a clause posts nothing and has an ``incomplete`` issue.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.absence.insured.days.rules import deducted_days
from italian_payroll_engine.absence.insured.handlers import MATERNITY, _span
from italian_payroll_engine.absence.insured.hours.rules import hours_pay
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.paternity.handlers import PATERNITY
from italian_payroll_engine.absence.insured.paternity.rules import employer_split
from italian_payroll_engine.absence.insured.permit.handlers import (
    HOURS_UNDERIVED,
    PERMITS,
)
from italian_payroll_engine.absence.insured.permit.inputs import (
    DisabilityPermitEvent,
    InsuredPermitKind,
)
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.rules import (
    PublicPay,
    paid_share,
)
from italian_payroll_engine.absence.insured.public.services import (
    clause_unread,
    post_public_leave,
    unpriced,
)
from italian_payroll_engine.absence.insured.violence.handlers import (
    VIOLENCE_HOURS_UNDERIVED,
)
from italian_payroll_engine.absence.insured.violence.inputs import (
    FEATURE as VIOLENCE,
)
from italian_payroll_engine.absence.insured.violence.inputs import (
    GenderViolenceLeaveEvent,
)
from italian_payroll_engine.decision.models import CalculationIssue
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
    from italian_payroll_engine.absence.insured.public.models import EmployerPaidLeave
    from italian_payroll_engine.absence.insured.public.rules import PublicPayer
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = [
    "by_payer",
    "handle_public_permit",
    "handle_public_span",
    "handle_public_violence",
]

type _Handler = Callable[[Any, _EventHandlerCtx], EventEffect]
type _PublicHandler = Callable[
    [Any, _EventHandlerCtx, InsuredTerms, PublicPayer], EventEffect
]

_ZERO = Decimal(0)
_HALF = Decimal("0.5")
#: The clause that pays each permit.
_PERMIT_CLAUSE = {
    InsuredPermitKind.DISABILITY: PublicLeave.DISABILITY_PERMITS,
    InsuredPermitKind.MEDICAL: PublicLeave.MEDICAL,
    InsuredPermitKind.MARRIAGE: PublicLeave.MARRIAGE,
}


def by_payer(private: _Handler, public: _PublicHandler) -> _Handler:
    """Return the handler of a leave INPS or the administration pays.

    Args:
        private: Handler of the leave of a private employee.
        public: Handler of the leave of a public employee.

    Returns:
        The handler that chooses by the employer of the run.
    """

    def handle(event: object, ctx: _EventHandlerCtx) -> EventEffect:
        terms = ctx.insured
        if terms is None or terms.public is None:
            return private(event, ctx)
        return public(event, ctx, terms, terms.public)

    return handle


def handle_public_span(
    event: MaternityLeaveEvent | PaternityLeaveEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    payer: PublicPayer,
) -> EventEffect:
    """Pay the days of a maternity or a paternity leave in the month.

    Returns:
        The effect of the leave.
    """
    maternity = isinstance(event, MaternityLeaveEvent)
    capability = MATERNITY if maternity else PATERNITY
    clause = payer.clause(PublicLeave(capability))
    span = _span(event, terms, capability)
    if clause is None:
        return clause_unread(capability)
    if terms.pay is None:
        return no_quota(capability)
    if isinstance(event, MaternityLeaveEvent):
        units, deduction = terms.pay.deducted(*span)
        days = (span[1] - span[0]).days + 1
    else:
        # The ten days of art. 27-bis: a day past them is refused.
        taken = employer_split(event, None, span)[0]
        units, deduction = deducted_days(terms.pay, taken)
        days = len(taken)
    deduction = terms.pay.bounded(deduction)
    paid = money(deduction * paid_share(terms.pay, clause))
    pay = PublicPay(units, deduction, paid, Decimal(days))
    return post_public_leave(
        capability, pay, span, clause.provenance.location, terms, ctx
    )


def _hours(
    hours: tuple[LeaveHours, ...],
    span: tuple[date, date],
    share: Decimal,
    ctx: _EventHandlerCtx,
    where: tuple[str, str],
) -> tuple[PublicPay, list[CalculationIssue]]:
    """Return the hours of leave in ``span``, their pay and what is paid of it.

    Returns:
        The pay of the hours and no issue; without an hourly base the hours
        with no amount, and the issue: a notice for hours paid whole, which
        do not need it.
    """
    taken = tuple(item for item in hours if span[0] <= item.day <= span[1])
    deduction = hours_pay(taken, span, ctx.hourly, *where, whole=True)
    count = sum((item.hours for item in taken), _ZERO)
    if isinstance(deduction, CalculationIssue):
        whole = share == 1
        units = count if whole else _ZERO
        pay = PublicPay(
            units, _ZERO, _ZERO, _ZERO, unpriced=count, unpriced_whole=whole
        )
        return pay, unpriced(deduction, share, count)
    return PublicPay(count, deduction, money(deduction * share), _ZERO), []


def handle_public_permit(
    event: DisabilityPermitEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    payer: PublicPayer,
) -> EventEffect:
    """Pay the days and hours of permit in the month.

    Returns:
        The effect of the permits.

    Raises:
        InvalidInputError: When a marriage leave spans more calendar days than
            its clause gives.
    """
    clause = payer.clause(_PERMIT_CLAUSE[event.kind])
    span = _span(event, terms, PERMITS)
    if clause is None:
        return clause_unread(PERMITS)
    if clause.max_days and (event.days[-1] - event.days[0]).days >= clause.max_days:
        name = "DisabilityPermitEvent.days"
        msg = f"{name}: a marriage leave is of {clause.max_days} consecutive days"
        raise InvalidInputError(msg, field=name, feature=PERMITS)
    if terms.pay is None:
        return no_quota(PERMITS)
    days = event.days_within(*span)
    units, quota = deducted_days(terms.pay, days)
    whole = terms.pay.bounded(quota)
    share = paid_share(terms.pay, clause)
    return _days_and_hours(
        (units, whole, money(whole * share), Decimal(len(days))),
        _hours(event.hours, span, share, ctx, (PERMITS, HOURS_UNDERIVED)),
        (PERMITS, span, clause),
        terms,
        ctx,
    )


def _days_and_hours(
    whole: tuple[Decimal, Decimal, Decimal, Decimal],
    hourly: tuple[PublicPay, list[CalculationIssue]],
    leave: tuple[str, tuple[date, date], EmployerPaidLeave],
    terms: InsuredTerms,
    ctx: _EventHandlerCtx,
) -> EventEffect:
    """Return the effect of a leave taken in days and in hours.

    Args:
        whole: Units, deduction, pay and number of the whole days.
        hourly: The pay of the hours, with their issues.
        leave: Capability, days and clause of the leave.
        terms: The terms of the run.
        ctx: The context of the handler.

    Returns:
        The effect of both together.
    """
    capability, span, clause = leave
    units, deduction, paid, days = whole
    hours, issues = hourly
    pay = replace(
        hours,
        units=units + hours.units,
        deduction=deduction + hours.deduction,
        paid=paid + hours.paid,
        days=days,
    )
    effect = post_public_leave(
        capability, pay, span, clause.provenance.location, terms, ctx
    )
    effect.issues += issues
    return effect


def handle_public_violence(
    event: GenderViolenceLeaveEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    payer: PublicPayer,
) -> EventEffect:
    """Pay the days and hours of the leave of art. 24 D.Lgs. 80/2015.

    Returns:
        The effect of the leave: every day at the share of the clause.

    Raises:
        InvalidInputError: When the leave is past the days of the clause.
    """
    clause = payer.clause(PublicLeave.GENDER_VIOLENCE)
    span = _span(event, terms, VIOLENCE)
    if clause is None:
        return clause_unread(VIOLENCE)
    if terms.pay is None:
        return no_quota(VIOLENCE)
    limit = clause.max_days or terms.rates.gender_violence.days
    taken = event.days_taken_before + len(event.days) + len(event.hours) * _HALF
    if taken > limit:
        msg = (
            f"GenderViolenceLeaveEvent: {taken} days of the leave are past the "
            f"{limit} the administration pays"
        )
        raise InvalidInputError(
            msg, field="GenderViolenceLeaveEvent.days", feature=VIOLENCE
        )
    days = tuple(day for day in event.days if span[0] <= day <= span[1])
    units, quota = deducted_days(terms.pay, days)
    whole = terms.pay.bounded(quota)
    share = paid_share(terms.pay, clause)
    where = (VIOLENCE, VIOLENCE_HOURS_UNDERIVED)
    return _days_and_hours(
        (units, whole, money(whole * share), Decimal(len(days))),
        _hours(event.hours, span, share, ctx, where),
        (VIOLENCE, span, clause),
        terms,
        ctx,
    )
