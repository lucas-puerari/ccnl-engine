"""The advances on the TFR a run pays and what they take off the fund.

A :class:`~ccnl_engine.events.TfrAdvanceEvent` states an advance the
employer paid.  The run pays it whole and keeps it in the state; the
settlement of the year takes it off the TFR (art. 2120 c. 9 c.c.,
"detratta, a tutti gli effetti"); the revaluation of the year counts it in
the fund up to the day of its payment.  The CCNL bounds what the
worker may ask for, not what the employer may agree to pay: an advance
beyond the clause is paid with a notice.  An advance above the TFR accrued
is refused.

The TFR accrued is the fund at 31 December of the year before, plus the
quotas of the year, the run's own included, less the advances of the year.
The revaluation of the year is left out: it accrues at 31 December or at
the end of the employment (art. 2120 cc. 4-5 c.c.).

The separate taxation of an advance (artt. 17 and 19 c. 4 TUIR) is not
modelled: the event is refused for an employer that withholds tax.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.errors import InvalidInputError, OutOfScopeError
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.pay_item.facade import TfrAdvanceItem
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.pay_item.services import _make_entry, _require_resolution
from ccnl_engine.run.types import RunKind
from ccnl_engine.severance.advance.inputs import FEATURE, TfrAdvanceEvent
from ccnl_engine.severance.advance.rules import advances_before, total
from ccnl_engine.severance.settlement.fund.services import _fund, _quotas_before
from ccnl_engine.severance.settlement.gap.models import (
    _FUND_UNKNOWN,
    _PERIOD_UNKNOWN,
    _QUOTAS_UNKNOWN,
    _Gap,
)
from ccnl_engine.severance.settlement.services import (
    TfrSettlementEffect,
    settle_terminations,
)

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.severance.advance.models import TfrAdvanceRule

__all__ = ["ADVANCE_PAID", "pay_tfr"]

#: Reason of the decision of an advance paid.
ADVANCE_PAID = "tfr_advance_paid"
_KIND = "tfr_advance_item"
_FIELD = "TfrAdvanceEvent.amount"
_ZERO = Decimal(0)
_DECEMBER = 12


def _check_run(ctx: RunContext) -> None:
    """Refuse an advance the engine cannot pay in this run.

    Raises:
        OutOfScopeError: When the employer withholds tax.
        InvalidInputError: When the December run of the year is closed: it
            revalued the fund without the advance.
    """
    if ctx.withholding_agent:
        msg = (
            "an advance on the TFR is taxed separately (artt. 17 and 19 c. 4 "
            "TUIR) by an employer that withholds tax, and that taxation is "
            "not modelled: a TfrAdvanceEvent is computed only for an employer "
            "that is not a withholding agent"
        )
        raise OutOfScopeError(
            msg,
            reason="tfr_advance_separate_taxation",
            feature=FEATURE,
            remediation=(
                "pay the advance outside the engine and state it in "
                "TfrFundBalance.advances, advances_taxable and advances_tax"
            ),
        )
    year = ctx.cp.year
    if any(
        r.kind is RunKind.REGULAR and r.month == _DECEMBER
        for r in ctx.opening.accrual.runs_of(year)
    ):
        msg = (
            f"the December run of {year} is closed and revalued the TFR fund: "
            f"state the TfrAdvanceEvent of {year} on that run or on an earlier one"
        )
        raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)


def _accrued(ctx: RunContext, run_quota: Decimal) -> Decimal | _Gap:
    """Return the TFR accrued before the advances of the run.

    Returns:
        The fund of the year before, the quotas of the year and the run's
        own, less the advances the earlier runs of the year paid; the gap
        of an unknown period, fund or quota.
    """
    period = ctx.request.employment_period
    if period is None:
        return _PERIOD_UNKNOWN
    fund = _fund(ctx, ctx.cp.year, period.started_on)
    if fund is None:
        return _FUND_UNKNOWN
    before = _quotas_before(ctx, period.started_on)
    if before is None:
        return _QUOTAS_UNKNOWN
    return fund.amount + before + run_quota - total(advances_before(ctx))


def _notice(code: str, message: str) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability=FEATURE,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _beyond_clause(
    rule: TfrAdvanceRule, amount: Decimal, accrued: Decimal, taken: Decimal
) -> tuple[CalculationIssue, ...]:
    """Return the notices of an advance the worker could not demand.

    Returns:
        One notice above the share of the accrued TFR and one for a second
        advance of the year; empty within the clause.
    """
    clause = rule.provenance.location
    section = "CCNL" if clause is None else f"CCNL {clause.section}"
    issues = []
    limit = money(rule.max_share * accrued)
    if amount > limit:
        issues.append(
            _notice(
                "tfr_advance_above_share",
                f"the advance of {amount} is above {rule.max_share:.0%} of the TFR "
                f"accrued, {limit} of {accrued} before the revaluation of the "
                f"year ({section}): the worker cannot demand it, the employer may "
                "pay it, and the run pays it whole",
            )
        )
    if rule.once_a_year and taken:
        issues.append(
            _notice(
                "tfr_advance_second_of_year",
                f"advances of {taken} were already paid in the year and the "
                f"worker may ask for one a year ({section}): the employer may pay "
                "another, and the run pays it",
            )
        )
    return tuple(issues)


def _unchecked(gap: _Gap) -> CalculationIssue:
    return CalculationIssue(
        code=f"tfr_advance_{gap.reason}",
        capability=FEATURE,
        message=f"the advance is paid as stated, not checked against the TFR: "
        f"{gap.message}",
        status=CalculationStatus.INCOMPLETE,
        fact=gap.fact,
        cause=gap.cause,
    )


def _advance(
    ctx: RunContext,
    event: TfrAdvanceEvent,
    evt_id: str,
    accrued: Decimal | _Gap,
    paid: Decimal,
) -> TfrSettlementEffect:
    """Return the payment of ``event`` after ``paid`` of the run's advances.

    Returns:
        The item, its entry, the decision and the notices.

    Raises:
        InvalidInputError: When the advance is above the TFR accrued.
    """
    ccnl = ctx.contract.ccnl
    rules = ccnl.work_rules
    rule = None if rules is None else rules.tfr_advance
    taken = total(advances_before(ctx)) + paid
    inputs: dict[str, Decimal | str] = {
        "advance": event.amount,
        "advances_before": taken,
    }
    if isinstance(accrued, _Gap):
        status, reason = CalculationStatus.INCOMPLETE, accrued.reason
        issues: tuple[CalculationIssue, ...] = (_unchecked(accrued),)
    else:
        left = accrued - paid
        if event.amount > left:
            msg = (
                f"the advance of {event.amount} is above the TFR accrued, {left}: "
                "the fund at 31 December of the year before and the quotas of "
                "the year, less the advances already paid"
            )
            raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
        status, reason = CalculationStatus.FINAL, ADVANCE_PAID
        inputs["accrued"] = left
        issues = ()
        if rule is not None:
            inputs["max_share"] = rule.max_share
            issues = _beyond_clause(rule, event.amount, left, taken)
    payment = ctx.contract.tctx.payment
    policy = _require_resolution(ctx.resolver, _KIND, ctx.policy_context).policy_id
    item = TfrAdvanceItem(
        item_id=evt_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=event.amount,
    )
    entry = _make_entry(
        f"tfr_advance_{evt_id}",
        evt_id,
        _KIND,
        ctx.cp,
        payment,
        AccountKind.TFR_SETTLEMENT,
        event.amount,
        policy_id=policy,
    )
    decision = CalculationDecision(
        capability=FEATURE,
        status=status,
        reason_code=reason,
        rule=f"{ccnl.meta.ccnl_id}:work_rules.tfr_advance",
        rule_version=str(ctx.cp.year),
        inputs=inputs,
        source=None if rule is None else rule.provenance.location,
        amount=event.amount,
    )
    return TfrSettlementEffect((item,), (entry,), (decision,), issues)


def pay_tfr(
    ctx: RunContext, run_quota: Decimal, *, run_to_pension_fund: bool
) -> TfrSettlementEffect:
    """Return the TFR the run pays: its advances, then its settlement.

    Args:
        ctx: Context of the run.
        run_quota: TFR the run accrued with the employer.
        run_to_pension_fund: The TFR of the run goes to a pension fund.

    Returns:
        The items, entries, decisions and issues of the ``TfrAdvanceEvent``
        of the run, then those of its computed settlement.
    """
    end = settle_terminations(ctx, run_quota, run_to_pension_fund=run_to_pension_fund)
    advances = [
        (f"{ctx.run_id}_evt{index}", event)
        for index, event in enumerate(ctx.request.events)
        if isinstance(event, TfrAdvanceEvent)
    ]
    if not advances:
        return end
    _check_run(ctx)
    accrued = _accrued(ctx, run_quota)
    paid = _ZERO
    parts = []
    for evt_id, event in advances:
        parts.append(_advance(ctx, event, evt_id, accrued, paid))
        paid += event.amount
    parts.append(end)
    return TfrSettlementEffect(
        tuple(item for part in parts for item in part.items),
        tuple(entry for part in parts for entry in part.entries),
        tuple(decision for part in parts for decision in part.decisions),
        tuple(issue for part in parts for issue in part.issues),
        end.rate,
    )
