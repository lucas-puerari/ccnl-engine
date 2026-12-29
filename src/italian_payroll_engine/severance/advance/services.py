"""The advances on the TFR a run pays and what they take off the fund.

A :class:`~italian_payroll_engine.events.TfrAdvanceEvent` states an advance the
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

An employer that withholds tax taxes the advance apart (artt. 17 and 19 c. 4
TUIR, :mod:`~italian_payroll_engine.severance.advance.tax.rules`); the settlement takes
the
tax back in its conguaglio.  An event without an amount pays the quota of the run
(:mod:`~italian_payroll_engine.severance.advance.monthly.rules`).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.severance.advance.inputs import FEATURE, TfrAdvanceEvent
from italian_payroll_engine.severance.advance.monthly.rules import (
    check_month_quota,
    month_quota_clause,
)
from italian_payroll_engine.severance.advance.notice.rules import (
    beyond_clause,
    unchecked,
)
from italian_payroll_engine.severance.advance.posting.services import (
    advance_postings,
    tax_decision,
    tax_issues,
    tax_postings,
)
from italian_payroll_engine.severance.advance.rules import advances_before, total
from italian_payroll_engine.severance.advance.tax.rules import (
    AccruedTfr,
    AdvanceTax,
    advance_tax,
)
from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
from italian_payroll_engine.severance.settlement.fund.services import (
    _fund,
    _quotas_before,
)
from italian_payroll_engine.severance.settlement.gap.models import (
    _FUND_UNKNOWN,
    _PERIOD_UNKNOWN,
    _QUOTAS_UNKNOWN,
    _Gap,
)
from italian_payroll_engine.severance.settlement.services import (
    TfrSettlementEffect,
    settle_terminations,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["ADVANCE_PAID", "pay_tfr"]

#: Reason of the decision of an advance paid.
ADVANCE_PAID = "tfr_advance_paid"
_FIELD = "TfrAdvanceEvent.amount"
_ZERO = Decimal(0)
_DECEMBER = 12


def _check_run(ctx: RunContext) -> None:
    """Refuse an advance the engine cannot pay in this run.

    Raises:
        InvalidInputError: When the December run of the year is closed: it
            revalued the fund without the advance.
    """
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


def _accrued(ctx: RunContext, run_quota: Decimal) -> AccruedTfr | _Gap:
    """Return the TFR accrued before the advances of the run.

    Returns:
        The fund of the year before, the quotas of the year and the run's
        own, with the advances the earlier runs of the year paid; the gap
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
    quotas = before + run_quota
    return AccruedTfr(period.started_on, fund, quotas, advances_before(ctx))


def _checked(
    ctx: RunContext,
    amount: Decimal,
    accrued: AccruedTfr | _Gap,
    earlier: tuple[TfrAdvancePaid, ...],
) -> tuple[CalculationDecision, tuple[CalculationIssue, ...]]:
    """Return the decision of an advance of ``amount`` after the ``earlier`` ones.

    Returns:
        The decision, final once checked against the TFR accrued, and its
        notices.

    Raises:
        InvalidInputError: When the advance is above the TFR accrued.
    """
    ccnl = ctx.contract.ccnl
    rules = ccnl.work_rules
    rule = None if rules is None else rules.tfr_advance
    taken = total(earlier)
    inputs: dict[str, Decimal | str] = {"advance": amount, "advances_before": taken}
    if isinstance(accrued, _Gap):
        status, reason = CalculationStatus.INCOMPLETE, accrued.reason
        issues: tuple[CalculationIssue, ...] = (unchecked(accrued),)
    else:
        left = accrued.left
        if amount > left:
            msg = (
                f"the advance of {amount} is above the TFR accrued, {left}: "
                "the fund at 31 December of the year before and the quotas of "
                "the year, less the advances already paid"
            )
            raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
        status, reason = CalculationStatus.FINAL, ADVANCE_PAID
        inputs["accrued"] = left
        issues = ()
        if rule is not None:
            inputs["max_share"] = rule.max_share
            issues = beyond_clause(rule, amount, left, taken)
    decision = CalculationDecision(
        capability=FEATURE,
        status=status,
        reason_code=reason,
        rule=f"{ccnl.meta.ccnl_id}:work_rules.tfr_advance",
        rule_version=str(ctx.cp.year),
        inputs=inputs,
        source=None if rule is None else rule.provenance.location,
        amount=amount,
    )
    return decision, issues


def _advance(
    ctx: RunContext,
    evt_id: str,
    event: TfrAdvanceEvent,
    amount: Decimal,
    accrued: AccruedTfr | _Gap,
    earlier: tuple[TfrAdvancePaid, ...],
) -> TfrSettlementEffect:
    """Return the payment of ``amount`` for ``event`` after the ``earlier`` ones.

    Returns:
        The item, its entries, the decisions, the notices and the advance the
        state keeps.
    """
    of_quota = event.amount is None
    notices = check_month_quota(ctx) if of_quota else ()
    clause = month_quota_clause(ctx) if of_quota else None
    decision, issues = _checked(ctx, amount, accrued, earlier)
    if clause is not None:
        rule = f"{ctx.contract.ccnl.meta.ccnl_id}:work_rules.monthly_tfr"
        decision = replace(decision, rule=rule, source=clause.location)
    item, paid = advance_postings(ctx, evt_id, amount)
    if not ctx.withholding_agent:
        kept = TfrAdvancePaid(event.event_date, amount)
        return TfrSettlementEffect(
            (item,), (paid,), (decision,), issues + notices, advances=(kept,)
        )
    tax = (
        AdvanceTax(gap=accrued)
        if isinstance(accrued, _Gap)
        else advance_tax(ctx, accrued, amount, of_quota=of_quota)
    )
    kept = TfrAdvancePaid(event.event_date, amount, tax.taxable, tax.tax)
    return TfrSettlementEffect(
        (item,),
        (paid, *tax_postings(ctx, evt_id, tax)),
        (decision, tax_decision(ctx, tax)),
        issues + notices + (tax_issues(tax) if isinstance(accrued, AccruedTfr) else ()),
        advances=(kept,),
    )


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
        of the run, then those of its computed settlement.  An event that
        pays the quota of a run that accrues none has no effect.
    """
    parts = []
    paid: tuple[TfrAdvancePaid, ...] = ()
    accrued = _accrued(ctx, run_quota)
    for index, event in enumerate(ctx.request.events):
        if not isinstance(event, TfrAdvanceEvent):
            continue
        _check_run(ctx)
        amount = run_quota if event.amount is None else event.amount
        if amount <= _ZERO:
            continue
        earlier = (*advances_before(ctx), *paid)
        if isinstance(accrued, AccruedTfr):
            accrued = replace(accrued, advances=earlier)
        evt_id = f"{ctx.run_id}_evt{index}"
        parts.append(_advance(ctx, evt_id, event, amount, accrued, earlier))
        paid += parts[-1].advances
    end = settle_terminations(
        ctx, run_quota, run_to_pension_fund=run_to_pension_fund, paid=paid
    )
    parts.append(end)
    return TfrSettlementEffect(
        tuple(item for part in parts for item in part.items),
        tuple(entry for part in parts for entry in part.entries),
        tuple(decision for part in parts for decision in part.decisions),
        tuple(issue for part in parts for issue in part.issues),
        end.rate,
        paid,
    )
