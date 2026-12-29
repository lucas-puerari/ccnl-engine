"""Withhold the damages of the worker by the clause of the CCNL.

A damage is a recovery of the employer (``employer_advance``) whose
``total_due`` is the cost documented.  The clause turns it into the sum
charged, bounds the instalments of the month together and takes what is left
from the pay of the end.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.personal_withholding.damage.rules import (
    charged,
    unknown_facts,
)
from italian_payroll_engine.personal_withholding.inputs import FEATURE
from italian_payroll_engine.personal_withholding.services import (
    post_personal_withholdings,
)

if TYPE_CHECKING:
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.personal_withholding.damage.models import (
        DamageCharge,
        DamageInstalments,
    )
    from italian_payroll_engine.personal_withholding.inputs import PersonalWithholding
    from italian_payroll_engine.personal_withholding.services import (
        PersonalWithholdingPostings,
    )

__all__ = ["FACTS_UNKNOWN", "NOT_CHARGED", "post_with_damages"]

_ZERO = Decimal(0)
#: Notice code of a damage charged without all its facts.
FACTS_UNKNOWN = "damage_facts_unknown"
#: Notice code of a damage the CCNL does not charge.
NOT_CHARGED = "damage_not_charged"


def _notice(code: str, message: str) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        capability=FEATURE,
        blocks=False,
    )


def _rule(ctx: RunContext) -> tuple[DamageCharge | None, DamageInstalments | Decimal]:
    rules = ctx.contract.ccnl.work_rules
    rule = None if rules is None else rules.damage_charge
    instalments = None if rules is None else rules.damage_instalments
    if (
        instalments is not None
        and instalments.subsectors
        and ctx.request.employer.subsector not in instalments.subsectors
    ):
        instalments = None
    if rule is None and instalments is None:
        msg = "the CCNL has no sourced measure of what a damage charges the worker"
        raise MissingRuleError(
            msg,
            feature=FEATURE,
            as_of=ctx.contract.tctx.competence,
            remediation="State the sum charged as total_due, without damage.",
        )
    if instalments is not None:
        return rule, instalments
    assert rule is not None
    return rule, rule.monthly_share


def _measured(
    rule: DamageCharge, stated: PersonalWithholding
) -> tuple[PersonalWithholding | None, tuple[CalculationIssue, ...]]:
    """Return the damage with the sum charged, and its notices.

    Returns:
        ``None`` for a damage the CCNL does not charge.
    """
    claim, key = stated.damage, stated.withholding_id
    if claim is None:
        return stated, ()
    total = charged(rule, claim, stated.total_due)
    if not total:
        message = f"the CCNL does not charge the damage {key}: nothing is withheld"
        return None, (_notice(NOT_CHARGED, message),)
    issues: tuple[CalculationIssue, ...] = ()
    unknown = unknown_facts(rule, claim)
    if unknown:
        names = ", ".join(f"DamageClaim.{name}" for name in unknown)
        message = f"the damage {key} charges {total} without {names}: state them"
        issues = (_notice(FACTS_UNKNOWN, message),)
    return replace(stated, total_due=total, whole_at_end=True), issues


def _within_the_month(
    ctx: RunContext,
    share: DamageInstalments | Decimal,
    damages: list[PersonalWithholding],
) -> list[PersonalWithholding]:
    """Bound the instalments of the damages of the month together.

    Returns:
        The damages, the oldest first, each with the instalment the share of
        the base salary leaves it; one without room starts after the run.
    """
    if isinstance(share, Decimal):
        room = money(ctx.regular_chain.base * share)
    else:
        chain = ctx.regular_chain
        basis = (
            chain.base + chain.seniority + chain.allowances_total
            if share.normal_pay
            else chain.base
        )
        room = money(basis * share.monthly_share)
    carried = {
        w.withholding_id: w.withheld
        for w in ctx.opening.cash.obligations.personal_withholdings
    }
    payment = ctx.request.payment_date
    bounded = []
    for damage in sorted(damages, key=lambda w: (w.notified_on, w.withholding_id)):
        left = damage.total_due - carried.get(damage.withholding_id, _ZERO)
        if damage.starts_on > payment or left <= 0:
            bounded.append(damage)
            continue
        stated = damage.installment
        taken = min(left, room) if stated is None else min(left, room, stated)
        room -= taken
        bounded.append(
            replace(damage, installment=taken)
            if taken
            else replace(damage, starts_on=payment + timedelta(days=1))
        )
    return bounded


def post_with_damages(
    ctx: RunContext, entries: tuple[LedgerEntry, ...]
) -> PersonalWithholdingPostings:
    """Withhold the personal withholdings of the run, the damages measured.

    Returns:
        :func:`post_personal_withholdings` of the run, each damage at the sum
        and the instalment of the clause, with its notices.
    """
    stated = ctx.request.personal_withholdings
    if all(w.damage is None for w in stated):
        return post_personal_withholdings(ctx, entries)
    rule, share = _rule(ctx)
    measured = [_measured(rule, w) if rule is not None else (w, ()) for w in stated]
    kept = [w for w, _ in measured if w is not None]
    damages = [w for w in kept if w.damage is not None]
    if not (ctx.installment_run.final or ctx.closes_employment):
        damages = _within_the_month(ctx, share, damages)
    others = [w for w in kept if w.damage is None]
    request = replace(ctx.request, personal_withholdings=(*others, *damages))
    posted = post_personal_withholdings(replace(ctx, request=request), entries)
    notices = tuple(issue for _, issues in measured for issue in issues)
    return replace(posted, issues=posted.issues + notices)
