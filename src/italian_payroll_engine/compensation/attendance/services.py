"""Post a sourced annual attendance award once, in its due month."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.holiday_bonus.services import (
    HolidayBonusSettlement,
    pays_month,
)
from italian_payroll_engine.compensation.presence.part_time.rules import presence_shares
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.attendance.models import AttendanceAward
    from italian_payroll_engine.period.context.services import RunContext

_KIND = "fixed_allowance_earning"


def _clause_due(ctx: RunContext) -> AttendanceAward | None:
    """Select an attendance clause from the current agreement.

    Returns:
        The clause when this run pays its due month; otherwise none.
    """
    clause = ctx.contract.ccnl.parameters.attendance_award
    day = ctx.contract.tctx.competence
    if clause is None or day.month != clause.pay_month or day < clause.effective_from:
        return None
    return clause if pays_month(ctx) else None


def attendance_issue(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Report missing day counts on the award run only.

    Returns:
        A missing fact for the due award, or no issues.
    """
    clause = _clause_due(ctx)
    if clause is None or ctx.request.annual_attendance is not None:
        return ()
    return (
        CalculationIssue(
            code="annual_attendance_unknown",
            message="State the actual and protected days of the attendance award year",
            status=CalculationStatus.INCOMPLETE,
            source=clause.provenance.location,
            fact="annual_attendance",
            capability="base_salary",
        ),
    )


def attendance_award(ctx: RunContext) -> HolidayBonusSettlement:
    """Price and post the annual attendance earning.

    Returns:
        The earning, bases and sourced decision, or an empty settlement.
    """
    clause, facts = _clause_due(ctx), ctx.request.annual_attendance
    if clause is None or facts is None:
        return HolidayBonusSettlement()
    ccnl, terms = ctx.contract.ccnl, ctx.contract.tctx
    day_share, hour_share = presence_shares(
        ccnl.parameters.presence_part_time_proration, ctx.request
    )
    amount = money(clause.amount(facts, day_share, hour_share))
    if not amount:
        return HolidayBonusSettlement()
    rule, version = _ccnl_rule(ccnl, terms.competence.year)
    item_id = f"attendance_award_{ctx.run_id}"
    item = FixedAllowanceEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=terms.payment,
        quantity=Decimal(1),
        amount=amount,
        source="Annual attendance award",
        allowance_code="ATTENDANCE_AWARD",
    )
    policy = _require_resolution(ctx.resolver, _KIND, ctx.policy_context).policy_id
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        terms.payment,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=policy,
    )
    decision = CalculationDecision(
        capability="base_salary",
        status=CalculationStatus.FINAL,
        reason_code="attendance_award_paid",
        rule=f"{rule}:parameters.attendance_award",
        rule_version=version,
        source=clause.provenance.location,
        amount=amount,
        inputs={
            "worked_days": Decimal(facts.worked_days),
            "protected_days": Decimal(facts.protected_days),
            "day_share": day_share,
            "hours_per_day_share": hour_share,
        },
    )
    return HolidayBonusSettlement(
        items=(item,),
        entries=(entry,),
        decisions=(decision,),
        amount=amount,
        taxed=(True, clause.tfr_relevant, True),
    )
