"""The effect of a leave a public administration pays: items, bases, decision."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.severance.public.base.rules import tfr_only_pay

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.public.rules import PublicPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.provenance.source.models import SourceLocation

__all__ = [
    "CLAUSE_UNREAD",
    "DAY_UNSETTLED",
    "EMPLOYER_PAYS",
    "HOURS_UNPRICED",
    "HOURS_WHOLE",
    "UNPAID",
    "clause_unread",
    "post_public_leave",
    "unpriced",
]

#: Issue of a leave no clause of the agreement of the administration is read for.
CLAUSE_UNREAD = "public_leave_clause_unread"
#: Notice of days whose deduction no clause of the agreement states.
DAY_UNSETTLED = "public_leave_day_unsettled"
#: Reason of the decision of a leave the administration pays.
EMPLOYER_PAYS = "public_employer_pays"
#: Notice, and reason of the decision, of hours paid whole and not priced.
HOURS_WHOLE = "public_leave_hours_paid_whole"
#: Reason of the decision of hours paid in part whose pay cannot be derived.
HOURS_UNPRICED = "public_leave_hours_unpriced"
#: Reason of the decision of days of leave without any pay.
UNPAID = "public_leave_unpaid"
_KIND = "absence_integration_item"


def clause_unread(capability: str) -> EventEffect:
    """Return the effect of a leave without a clause: INPS is not its payer.

    Returns:
        No item, and the issue that says so.
    """
    issue = CalculationIssue(
        code=CLAUSE_UNREAD,
        message=(
            "a public administration pays the leave itself, on the terms of its "
            "agreement (D.Lgs. 151/2001 art. 2 c. 2), and the bundle does not "
            "hold the clause: nothing is posted for the leave"
        ),
        status=CalculationStatus.INCOMPLETE,
        capability=capability,
        cause=IssueCause.RULE,
    )
    return EventEffect(issues=[issue])


def unpriced(
    issue: CalculationIssue, share: Decimal, hours: Decimal
) -> list[CalculationIssue]:
    """Return the issues of hours of leave whose hourly pay cannot be derived.

    Args:
        issue: Why it cannot.
        share: Share of the pay the administration pays for the hours.
        hours: The hours of leave in the month.

    Returns:
        ``issue``; for hours paid whole, which take nothing off the month
        whatever they are worth, a notice that they have no amount.
    """
    if share != 1:
        return [issue]
    return [
        CalculationIssue(
            code=HOURS_WHOLE,
            message=(
                f"{hours} hours of leave are paid whole: the pay of the month does "
                "not change, but the hours have no amount, because the hourly base "
                "of the agreement is not verified or cannot be derived"
            ),
            status=CalculationStatus.FINAL,
            capability=issue.capability,
            cause=IssueCause.RULE,
            blocks=False,
        )
    ]


def _reason(pay: PublicPay) -> tuple[CalculationStatus, str]:
    """Return the status and the reason of the decision of ``pay``.

    Returns:
        Incomplete only for hours paid in part that have no amount.
    """
    if pay.unpriced and pay.unpriced_whole:
        return CalculationStatus.FINAL, HOURS_WHOLE
    if pay.unpriced:
        return CalculationStatus.INCOMPLETE, HOURS_UNPRICED
    unpaid = pay.deduction and not pay.paid
    return CalculationStatus.FINAL, UNPAID if unpaid else EMPLOYER_PAYS


def _amounts(pay: PublicPay) -> dict[str, Decimal | str]:
    """Return the amounts of ``pay`` a decision states.

    Returns:
        What is deducted and paid; with hours that have no amount, those hours
        and the amounts of the whole days only, when there are any.
    """
    amounts: dict[str, Decimal | str] = {
        "deduction": pay.deduction,
        "paid": pay.paid,
        "figurative_pay": pay.figurative,
    }
    if not pay.unpriced:
        return amounts
    return {**(amounts if pay.deduction else {}), "hours_not_priced": pay.unpriced}


def _day_notice(
    capability: str, pay: PublicPay, terms: InsuredTerms
) -> list[CalculationIssue]:
    """Say that the agreement does not state what a day without pay takes off.

    Returns:
        A notice on days whose loss depends on it; none for a leave paid whole,
        which loses nothing at any quota.
    """
    payer, month = terms.public, terms.pay
    if payer is None or month is None or not payer.day_unsettled:
        return []
    if pay.paid == pay.deduction and not pay.outside_tfs:
        return []
    method = month.quota.method.value
    return [
        CalculationIssue(
            code=DAY_UNSETTLED,
            message=(
                f"the days of leave are deducted by {method}, a reading: the "
                "agreement of the administration does not say what a day without "
                "pay takes off (work_rules.absence_rules); compare the deduction "
                "with the quota the administration applies"
            ),
            status=CalculationStatus.PROVISIONAL,
            capability=capability,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
    ]


def post_public_leave(
    capability: str,
    pay: PublicPay,
    span: tuple[date, date],
    source: SourceLocation | None,
    terms: InsuredTerms,
    ctx: _EventHandlerCtx,
    *,
    path: str = "insured_absence.employer_paid",
) -> EventEffect:
    """Return the effect of a leave the administration pays.

    Both lines are ordinary pay.  The TFS and TFR base loses only
    ``pay.outside_tfs``, less the elements it never had, whatever is paid.

    Args:
        capability: Capability of the leave.
        pay: The pay of the leave in the month.
        span: First and last day of leave in the month.
        source: The clause or the law the pay is of.
        terms: The terms of the run.
        ctx: The context of the handler.
        path: Path of the rule in the agreement.

    Returns:
        The items, entries, base deltas and decision of the leave, who pays its
        days (the administration, never an insurer), and the notice of days whose
        deduction the agreement does not state.  Hours without an hourly pay
        leave the decision without an amount.
    """
    effect = post_lines(
        (
            ("abs", -pay.deduction, _KIND, pay.units),
            ("own", pay.paid, _KIND, pay.days),
        ),
        ctx,
    )
    never = Decimal(0) if terms.pay is None else terms.pay.outside_tfr
    effect.tfr_delta = -money(pay.outside_tfs * (1 - never))
    if pay.outside_tfs and terms.pay is not None:
        ccnl, month = ctx.hourly.ccnl, terms.pay
        if ccnl is not None and month.monthly:
            only = tfr_only_pay(month.chain, ccnl.meta, absence_only=True)
            effect.tfr_only_lost = money(pay.outside_tfs * only / month.monthly)
    effect.figurative_pay = pay.figurative
    unpaid = pay.deduction and not pay.paid
    effect.cover = DayCover.NOBODY if unpaid else DayCover.EMPLOYER
    effect.issues = _day_notice(capability, pay, terms)
    status, reason = _reason(pay)
    effect.decisions = [
        CalculationDecision(
            capability=capability,
            status=status,
            reason_code=reason,
            rule=terms.rule.replace("insured_absence", path),
            rule_version=terms.rule_version,
            inputs={
                "first_day": span[0].isoformat(),
                "last_day": span[1].isoformat(),
                **_amounts(pay),
            },
            source=source,
            amount=None if pay.unpriced else pay.paid,
        )
    ]
    return effect
