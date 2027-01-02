"""Handler of a disciplinary fine: the amount the run withholds.

The law caps a fine at four hours of base pay (art. 7 c. 4 L. 300/1970,
"la multa non può essere disposta per un importo superiore a quattro ore
della retribuzione base"); Commercio art. 242 point 3 repeats it on the
normal pay of art. 210.  A CCNL may cap the fines of some levels lower, at a
share of one day or some hours of pay
(:mod:`~italian_payroll_engine.personal_withholding.fine.rules`).  The
agreement of a public area may set the fine in euro instead: its range then
takes the place of the four hours.
The handler values four hours at the CCNL hourly base and records the fine,
the caps and the amount to withhold in a ``disciplinary_fine`` decision; a
fine above the lowest cap is withheld up to it, and a notice reports the
rest.  Where the hourly base or the day of pay cannot be derived, a notice
says which cap was not checked.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.personal_withholding.fine.derived.rules import (
    derived_fine_cap,
)
from italian_payroll_engine.personal_withholding.fine.inputs import FEATURE
from italian_payroll_engine.personal_withholding.fine.rules import (
    cap_amount,
    cap_name,
    ccnl_cap,
    lower_cap,
)

if TYPE_CHECKING:
    from italian_payroll_engine.personal_withholding.fine.inputs import (
        DisciplinaryFineEvent,
    )
    from italian_payroll_engine.personal_withholding.fine.rules import CcnlFineCap
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.working_time.hourly.policies import HourlyBase

__all__ = ["CAP_HOURS", "FINE_WITHHELD", "_handle_disciplinary_fine"]

#: Reason of the decision that withholds the fine.
FINE_WITHHELD = "disciplinary_fine_withheld"
#: Hours of base pay a fine may reach (art. 7 c. 4 L. 300/1970).
CAP_HOURS = Decimal(4)
_SOURCE = "art. 7 c. 4 L. 300/1970"
_FIELD = "DisciplinaryFineEvent.amount"


def _notice(code: str, message: str, fact: str | None = None) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability=FEATURE,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        fact=fact,
        blocks=False,
    )


@dataclass(frozen=True, slots=True)
class _Limit:
    """The most of a fine the run may withhold and what it reports of it.

    Attributes:
        amount: The lowest cap; the fine itself when none could be checked.
        name: What the lowest cap is, for the notice of a fine above it.
        inputs: The caps, for the decision.
        issues: The notices of the caps not checked or not chosen.
        source: The CCNL clause of the lowest cap, ``None`` for the law.
    """

    amount: Decimal
    name: str = ""
    inputs: dict[str, Decimal] = field(default_factory=dict)
    issues: tuple[CalculationIssue, ...] = ()
    source: SourceLocation | None = None


def _amount_limit(event: DisciplinaryFineEvent, ctx: _EventHandlerCtx) -> _Limit | None:
    """Apply a range in euro set by the agreement in place of the four hours.

    Returns:
        The maximum amount, with a notice for a fine under the minimum, or
        ``None`` when the agreement sets no amount.
    """
    clause = ccnl_cap(event, ctx.hourly)
    if clause is None or clause.rule.amount is None:
        return None
    most, least = clause.rule.amount, clause.rule.minimum_amount
    inputs = {"cap": most}
    issues: tuple[CalculationIssue, ...] = ()
    if least is not None:
        inputs["minimum"] = least
        if event.amount < least:
            issue = _notice(
                "disciplinary_fine_below_minimum",
                f"the CCNL sets the fine from {least} to {most}: the fine of "
                f"{event.amount} is withheld as stated",
            )
            issues = (issue,)
    return _Limit(
        most,
        f"the maximum fine of the CCNL, {most}",
        inputs,
        issues,
        clause.rule.provenance.location,
    )


def _monthly_limit(
    event: DisciplinaryFineEvent, ctx: _EventHandlerCtx
) -> _Limit | None:
    """Apply a special statutory cap without requesting an hourly divisor.

    Returns:
        The limit and source, or none when this regime does not apply.
    """
    terms = ctx.hourly
    clause = ccnl_cap(event, terms)
    if clause is None or clause.rule.monthly_thirtieths is None:
        return None
    days = Decimal(clause.rule.monthly_thirtieths)
    source = clause.rule.provenance.location
    chain = terms.month_chain or terms.chain
    if chain is None:
        issue = _notice(
            "disciplinary_fine_cap_unchecked",
            "Fixed monthly pay is unavailable for the special disciplinary fine cap.",
        )
        return _Limit(event.amount, issues=(issue,), source=source)
    fixed = chain.base + chain.seniority + chain.allowances_total
    cap = money(fixed * days / 30)
    return _Limit(
        cap,
        f"{days} thirtieths of fixed monthly pay, {cap}",
        {"fixed_monthly_pay": fixed, "cap_thirtieths": days, "cap": cap},
        source=source,
    )


def _limit(event: DisciplinaryFineEvent, ctx: _EventHandlerCtx) -> _Limit:
    """Return the lowest of the legal and the CCNL cap of the fine.

    Returns:
        Four hours of the hourly base, or the CCNL cap when lower; the cap of
        the CCNL alone when it sets an amount or thirtieths of the month; the
        whole fine and a notice without an hourly base.
    """
    special = _amount_limit(event, ctx) or _monthly_limit(event, ctx)
    if special is not None:
        return special
    try:
        base = ctx.hourly.base(event.event_date, _FIELD, FEATURE)
    except (InvalidInputError, MissingRuleError):
        derived = derived_fine_cap(event, ctx.hourly)
        if derived is not None:
            cap, divisor, source, reading = derived
            issue = _notice(
                "disciplinary_fine_derived_hour",
                f"fine-only derived hour: monthly pay / ({reading}) = monthly pay / "
                f"{divisor} ({source.section}); this is not an overtime "
                "or premium hourly base",
            )
            return _Limit(
                cap,
                f"four hours of derived pay, {cap} ({source.section})",
                {"cap_hours": CAP_HOURS, "cap": cap, "derived_divisor": divisor},
                (issue,),
                source,
            )
        issue = _notice(
            "disciplinary_fine_cap_unchecked",
            f"the CCNL hourly base cannot be derived on {event.event_date}: "
            f"the fine of {event.amount} is withheld as stated, unchecked "
            f"against the cap of four hours of base pay ({_SOURCE})",
        )
        return _Limit(event.amount, issues=(issue,))
    amount = money(CAP_HOURS * base.rate)
    legal = _Limit(
        amount,
        f"four hours of base pay, {amount} ({_SOURCE})",
        {"cap_hours": CAP_HOURS, "cap": amount},
    )
    clause = ccnl_cap(event, ctx.hourly)
    if clause is not None:
        return _with_ccnl_cap(event, ctx, base, legal, clause)
    return legal


def _with_ccnl_cap(
    event: DisciplinaryFineEvent,
    ctx: _EventHandlerCtx,
    base: HourlyBase,
    legal: _Limit,
    clause: CcnlFineCap,
) -> _Limit:
    """Return the lower of ``legal`` and the CCNL cap ``clause``.

    Returns:
        ``legal`` with a notice when the day of pay cannot be derived; else
        the lowest cap, with a notice when the day is that of the full time
        of a part-time worker, or the fine would pass the cap of an
        unjustified absence the event does not rule out.
    """
    rule, cap = lower_cap(clause, event, ctx.hourly, base)
    if cap is None:
        issue = _notice(
            "disciplinary_fine_ccnl_cap_unchecked",
            f"the CCNL caps the fine at {cap_name(rule)} and has no "
            "verified rule on the day: the fine is checked against four hours of "
            f"base pay only ({_SOURCE})",
        )
        return replace(legal, issues=(issue,))
    hours, share = rule.hours, rule.daily_share
    measure = (
        {"ccnl_cap_hours": hours}
        if hours is not None
        else {"ccnl_cap_share": share or Decimal(0)}
    )
    limit = replace(legal, inputs={**legal.inputs, **measure, "ccnl_cap": cap})
    if cap < legal.amount:
        limit = replace(
            limit,
            amount=cap,
            name=f"{cap_name(rule)}, {cap} (CCNL)",
            source=rule.provenance.location,
        )
    if ctx.hourly.part_time and hours is None:
        issue = _notice(
            "disciplinary_fine_part_time_day",
            f"the CCNL cap of {cap} is measured on a full-time day of pay: the "
            "day of the part-time worker may be shorter and its cap lower",
        )
        limit = replace(limit, issues=(issue,))
    if clause.absence_rule is None:
        return limit
    absence = cap_amount(clause.absence_rule, event, ctx.hourly, base)
    if absence is None or event.amount <= absence:
        return limit
    unstated = event.unjustified_absence is None
    fact = "unjustified_absence" if unstated else "absence_days"
    asked = f"whether the fine of {event.amount} is one" if unstated else "its days"
    issue = _notice(
        "disciplinary_fine_reason_unstated",
        "the CCNL caps the fine for an unjustified absence at "
        f"{cap_name(clause.absence_rule)}, {absence}, and the event does not say "
        f"{asked}: state DisciplinaryFineEvent.{fact}",
        fact,
    )
    return replace(limit, issues=(*limit.issues, issue))


def _handle_disciplinary_fine(
    event: DisciplinaryFineEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Cap the fine and record the amount to withhold from the net pay.

    Returns:
        No item and no posting: the ``disciplinary_fine`` decision with the
        fine, the caps and the amount withheld, and a notice when the fine
        exceeds the lowest cap or a cap could not be checked.
    """
    limit = _limit(event, ctx)
    withheld = min(event.amount, limit.amount)
    issues = list(limit.issues)
    if withheld < event.amount:
        issues.append(
            _notice(
                "disciplinary_fine_above_cap",
                f"the fine of {event.amount} exceeds {limit.name}: {withheld} is "
                f"withheld and {event.amount - withheld} is not",
            )
        )
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=FINE_WITHHELD,
        rule=f"{ctx.hourly.ruleset}:{FEATURE}",
        rule_version=ctx.hourly.version,
        amount=withheld,
        inputs={"fine": event.amount, "withheld": withheld, **limit.inputs},
        source=limit.source,
    )
    return EventEffect(decisions=[decision], issues=issues)
