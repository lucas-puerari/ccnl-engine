"""Post the interest of a TFR paid past the term of the CCNL.

The interest is income of the same category as the TFR it accrued on (art. 6
c. 2 TUIR, "gli interessi moratori e gli interessi per dilazione di pagamento
costituiscono redditi della stessa categoria di quelli da cui derivano i
crediti"): it is posted with the TFR, taxed apart at its rate and out of the
INPS base.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import SEVERANCE_WITHHOLDING
from italian_payroll_engine.pay_item.facade import TfrSettlementItem
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution
from italian_payroll_engine.termination.inputs import TerminationTFREvent

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.severance.settlement.interest.models import (
        LateTfrInterest,
    )

__all__ = ["RATE_UNSTATED", "LateInterest", "late_interest"]

#: Notice of a TFR paid late without the rate of its interest.
RATE_UNSTATED = "tfr_late_interest_rate_unstated"
_CAPABILITY = "termination_tfr"
_KIND = "tfr_settlement_item"
_YEAR = 365
_ZERO = Decimal(0)


@dataclass(frozen=True)
class LateInterest:
    """The item, the entries, the decision and the notice of the interest."""

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = field(default_factory=tuple)
    issues: tuple[CalculationIssue, ...] = ()


def _rule(ctx: RunContext, event: TerminationTFREvent) -> LateTfrInterest | None:
    work = ctx.contract.ccnl.work_rules
    rule = None if work is None else work.late_tfr_interest
    if rule is None and event.official_rate is not None:
        msg = "the CCNL sets no interest on a TFR paid late"
        raise InvalidInputError(
            msg, field="TerminationTFREvent.official_rate", feature=_CAPABILITY
        )
    return rule


def late_interest(
    ctx: RunContext, items: tuple[PayItem, ...], tax_rate: Decimal | None
) -> LateInterest:
    """Return the interest of the TFR the run pays past the term of the CCNL.

    Args:
        ctx: Context of the run.
        items: Pay items of the run, the settled TFR included.
        tax_rate: Rate the computed settlement taxed the TFR with.

    Returns:
        The interest on the TFR for the days after the term, or after the
        end of the employment for a CCNL that says so, on a year of 365 days;
        a notice that does not block without the official rate; nothing for a
        TFR paid within the term, or not paid.
    """
    event = next(
        (e for e in ctx.request.events if isinstance(e, TerminationTFREvent)), None
    )
    rule = None if event is None else _rule(ctx, event)
    if event is None or rule is None:
        return LateInterest()
    paid = sum((i.amount for i in items if i.kind == _KIND), _ZERO)
    term = rule.term(event.event_date)
    days = (ctx.contract.tctx.payment - term).days
    if days <= 0 or not paid:
        return LateInterest()
    if event.official_rate is None:
        return LateInterest(issues=(_unstated(rule, term, days),))
    if rule.legal_from_end:
        days = (ctx.contract.tctx.payment - event.event_date).days
    rate = event.official_rate + rule.points
    amount = money(paid * rate * days / _YEAR)
    separate = event.separate_tax_rate if tax_rate is None else tax_rate
    tax = None if separate is None else money(amount * separate)
    inputs: dict[str, Decimal | str] = {
        "tfr_paid": paid,
        "term": term.isoformat(),
        "days_late": str(days),
        "official_rate": event.official_rate,
        "interest_rate": rate,
        "separate_tax": "not_computed" if tax is None else tax,
    }
    ccnl = ctx.contract.ccnl
    ruleset = ccnl.ruleset
    decision = CalculationDecision(
        capability=_CAPABILITY,
        status=CalculationStatus.FINAL,
        reason_code="late_interest",
        rule=f"ccnl/{ccnl.meta.ccnl_id}:work_rules.late_tfr_interest",
        rule_version=str(ctx.fiscal_year) if ruleset is None else ruleset.version,
        inputs=inputs,
        source=rule.provenance.location,
        amount=amount,
    )
    item, entries = _posting(ctx, amount, tax)
    return LateInterest((item,), entries, (decision,))


def _unstated(rule: LateTfrInterest, term: date, days: int) -> CalculationIssue:
    owed = (
        "the legal interest from the end of the employment"
        if rule.legal_from_end
        else f"an interest at the official rate plus {rule.points * 100} points"
    )
    return CalculationIssue(
        code=RATE_UNSTATED,
        capability=_CAPABILITY,
        message=(
            f"the TFR is paid {days} days past its term of {term}: when the delay "
            f"is not of the worker the CCNL owes {owed}; state "
            "TerminationTFREvent.official_rate, none is posted"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="official_rate",
        blocks=False,
    )


def _posting(
    ctx: RunContext, amount: Decimal, tax: Decimal | None
) -> tuple[PayItem, tuple[LedgerEntry, ...]]:
    """Return the item of the interest and its entries.

    Returns:
        A settlement item, its entry on the TFR paid and the separate tax,
        left out when the run has no rate for the TFR.
    """
    item_id = f"tfr_interest_{ctx.run_id}"
    payment = ctx.contract.tctx.payment
    policy = _require_resolution(ctx.resolver, _KIND, ctx.policy_context).policy_id
    item = TfrSettlementItem(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=amount,
    )
    posted: list[tuple[str, AccountKind, Decimal, str | None]] = [
        ("", AccountKind.TFR_SETTLEMENT, amount, None)
    ]
    if tax is not None:
        posted.append(("_tax", AccountKind.SEPARATE_TAX, tax, SEVERANCE_WITHHOLDING))
    return item, tuple(
        _make_entry(
            f"{item_id}{suffix}",
            item_id,
            _KIND,
            ctx.cp,
            payment,
            account,
            value,
            policy_id=policy,
            remittance_code=code,
        )
        for suffix, account, value, code in posted
    )
