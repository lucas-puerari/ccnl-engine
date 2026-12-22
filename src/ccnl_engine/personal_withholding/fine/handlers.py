"""Handler of a disciplinary fine: the amount the run withholds.

The law caps a fine at four hours of base pay (art. 7 c. 4 L. 300/1970,
"la multa non può essere disposta per un importo superiore a quattro ore
della retribuzione base"); Commercio art. 242 point 3 repeats it on the
normal pay of art. 210.  A CCNL may cap the fines of some levels lower, at a
share of one day of pay (:mod:`~ccnl_engine.personal_withholding.fine.rules`).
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

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.errors import InvalidInputError, MissingRuleError
from ccnl_engine.event.handlers import EventEffect, _EventHandlerCtx
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.personal_withholding.fine.inputs import FEATURE
from ccnl_engine.personal_withholding.fine.rules import ccnl_cap, daily_pay

if TYPE_CHECKING:
    from ccnl_engine.personal_withholding.fine.inputs import DisciplinaryFineEvent
    from ccnl_engine.personal_withholding.fine.rules import CcnlFineCap
    from ccnl_engine.provenance.source.models import SourceLocation
    from ccnl_engine.working_time.hourly.policies import HourlyBase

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


def _limit(event: DisciplinaryFineEvent, ctx: _EventHandlerCtx) -> _Limit:
    """Return the lowest of the legal and the CCNL cap of the fine.

    Returns:
        Four hours of the hourly base, or the CCNL share of a day of pay
        when lower; the whole fine and a notice without an hourly base.
    """
    try:
        base = ctx.hourly.base(event.event_date, _FIELD, FEATURE)
    except (InvalidInputError, MissingRuleError):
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
    return legal if clause is None else _with_ccnl_cap(event, ctx, base, legal, clause)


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
    share = clause.rule.daily_share
    day = daily_pay(event, ctx.hourly, base)
    if day is None:
        issue = _notice(
            "disciplinary_fine_ccnl_cap_unchecked",
            f"the CCNL caps the fine at {share:.0%} of a day of pay and has no "
            "verified rule on the day: the fine is checked against four hours of "
            f"base pay only ({_SOURCE})",
        )
        return replace(legal, issues=(issue,))
    cap = money(share * day)
    limit = replace(
        legal, inputs={**legal.inputs, "ccnl_cap_share": share, "ccnl_cap": cap}
    )
    if cap < legal.amount:
        limit = replace(
            limit,
            amount=cap,
            name=f"{share:.0%} of a day of pay, {cap} (CCNL)",
            source=clause.rule.provenance.location,
        )
    if ctx.hourly.part_time:
        issue = _notice(
            "disciplinary_fine_part_time_day",
            f"the CCNL cap of {cap} is measured on a full-time day of pay: the "
            "day of the part-time worker may be shorter and its cap lower",
        )
        limit = replace(limit, issues=(issue,))
    if clause.absence_rule is None:
        return limit
    absence = clause.absence_rule.daily_share
    if event.amount <= money(absence * day):
        return limit
    issue = _notice(
        "disciplinary_fine_reason_unstated",
        f"the CCNL caps the fine for an unjustified absence at {absence:.0%} of a "
        f"day of pay, {money(absence * day)}, and the event does not say whether "
        f"the fine of {event.amount} is one: state "
        "DisciplinaryFineEvent.unjustified_absence",
        "unjustified_absence",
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
