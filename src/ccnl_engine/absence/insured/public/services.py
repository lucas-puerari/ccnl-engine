"""The effect of a leave a public administration pays: items, bases, decision."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.posting.services import post_lines
from ccnl_engine.absence.payer.models import DayCover
from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.event.handlers import EventEffect
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.public.rules import PublicPay
    from ccnl_engine.absence.insured.services import InsuredTerms
    from ccnl_engine.event.handlers import _EventHandlerCtx
    from ccnl_engine.provenance.source.models import SourceLocation

__all__ = [
    "CLAUSE_UNREAD",
    "EMPLOYER_PAYS",
    "UNPAID",
    "clause_unread",
    "post_public_leave",
    "unpriced",
]

#: Issue of a leave no clause of the agreement of the administration is read for.
CLAUSE_UNREAD = "public_leave_clause_unread"
#: Reason of the decision of a leave the administration pays.
EMPLOYER_PAYS = "public_employer_pays"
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


def unpriced(issue: CalculationIssue, share: Decimal) -> list[CalculationIssue]:
    """Return the issues of hours of leave whose hourly pay cannot be derived.

    Args:
        issue: Why it cannot.
        share: Share of the pay the administration pays for the hours.

    Returns:
        ``issue``; nothing for hours paid whole, which take nothing off the
        month whatever they are worth.
    """
    return [] if share == 1 else [issue]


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
        The items, entries, base deltas and decision of the leave, and who pays
        its days: the administration, never an insurer.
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
    effect.figurative_pay = pay.figurative
    unpaid = pay.deduction and not pay.paid
    effect.cover = DayCover.NOBODY if unpaid else DayCover.EMPLOYER
    effect.decisions = [
        CalculationDecision(
            capability=capability,
            status=CalculationStatus.FINAL,
            reason_code=UNPAID if unpaid else EMPLOYER_PAYS,
            rule=terms.rule.replace("insured_absence", path),
            rule_version=terms.rule_version,
            inputs={
                "first_day": span[0].isoformat(),
                "last_day": span[1].isoformat(),
                "deduction": pay.deduction,
                "paid": pay.paid,
                "figurative_pay": pay.figurative,
            },
            source=source,
            amount=pay.paid,
        )
    ]
    return effect
