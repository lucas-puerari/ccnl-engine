"""Post a sourced annual attendance award, in its due month or at the exit."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.attendance.models import AnnualAttendance
from italian_payroll_engine.compensation.attendance.rules import (
    active_days,
    leaver_year,
)
from italian_payroll_engine.compensation.holiday_bonus.services import (
    HolidayBonusSettlement,
    pays_month,
)
from italian_payroll_engine.compensation.presence.part_time.rules import (
    presence_shares,
    week_share,
)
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
    from datetime import date

    from italian_payroll_engine.compensation.attendance.models import AttendanceAward
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.source.models import SourceLocation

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


@dataclass(frozen=True)
class _ExitAward:
    """The award the last pay owes to a leaver.

    Attributes:
        clause: The award clause.
        source: The text that gives the right to a leaver.
        first: First employed day of the award year.
        elapsed: Calendar days from it to the last one counted.
        limit: Largest count taken as one of that year.
        days: The days of presence; ``None`` when they must be stated.
    """

    clause: AttendanceAward
    source: SourceLocation | None
    first: date
    elapsed: int
    limit: int
    days: AnnualAttendance | None


def _exit_days(
    ctx: RunContext, clause: AttendanceAward, limit: int
) -> AnnualAttendance | None:
    """Return the days of presence of the award year due at the exit.

    A year too short to earn anything needs no count.  A plan repeats its
    default facts on every run: a count above ``limit`` is that of the award
    already paid in its month, and it is not paid again.

    Returns:
        The days, or ``None`` when unstated or of another award year.
    """
    parameters = ctx.contract.ccnl.parameters
    share, _ = presence_shares(parameters.presence_part_time_proration, ctx.request)
    most = AnnualAttendance(worked_days=limit, protected_days=0)
    if not clause.amount(most, share):
        return AnnualAttendance(worked_days=0, protected_days=0)
    days = ctx.request.annual_attendance
    if days is None or days.worked_days + days.protected_days > limit:
        return None
    return days


def _day_limit(ctx: RunContext, first: date, elapsed: int) -> int:
    """Return the most days of presence the award year due at the exit can hold.

    Returns:
        Its calendar days in the active months, at the share of the week the
        roster works where the agreement prorates the days of presence.
    """
    if not ctx.contract.ccnl.parameters.presence_part_time_proration:
        return elapsed
    pattern = ctx.request.work_pattern
    months = None if pattern is None else pattern.months
    return int(active_days(first, elapsed, months) * week_share(ctx.request))


def _exit_due(ctx: RunContext) -> _ExitAward | None:
    """Select the award a leaver takes with the last pay.

    Returns:
        The award; ``None`` outside the last pay and for an agreement that
        gives no right at the exit.
    """
    clause = ctx.contract.ccnl.parameters.attendance_award
    period, month = ctx.request.employment_period, ctx.request.period_id
    ended = None if period is None else period.ended_on
    if clause is None or clause.at_exit is None or period is None or ended is None:
        return None
    if (
        (ended.year, ended.month) != (month.year, month.month)
        or ended < clause.effective_from
        or not pays_month(ctx)
    ):
        return None
    first, elapsed = leaver_year(period, ended, clause.pay_month)
    limit = _day_limit(ctx, first, elapsed)
    return _ExitAward(
        clause=clause,
        source=clause.at_exit.location,
        first=first,
        elapsed=elapsed,
        limit=limit,
        days=_exit_days(ctx, clause, limit),
    )


def _exit_notice(award: _ExitAward) -> tuple[CalculationIssue, ...]:
    """Name the day counts a leaver's award needs, without blocking the pay.

    Returns:
        One notice when the days of the award year are not stated.
    """
    if award.days is not None:
        return ()
    last = award.first + timedelta(days=award.elapsed - 1)
    return (
        CalculationIssue(
            code="attendance_award_at_exit_unstated",
            message=(
                "the last pay holds no attendance award: state in "
                "PeriodFacts.annual_attendance the actual and protected days "
                f"from {award.first} to {last}; a count above "
                f"{award.limit} is taken as that of another year"
            ),
            status=CalculationStatus.PROVISIONAL,
            source=award.source,
            fact="annual_attendance",
            capability="base_salary",
            blocks=False,
        ),
    )


def attendance_issue(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Report missing day counts on the award run and on the last pay.

    Returns:
        A missing fact for the due award, a notice for that of a leaver, or
        no issues.
    """
    closing = _exit_due(ctx)
    if closing is not None:
        return _exit_notice(closing)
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
    source = None if clause is None else clause.provenance.location
    reason = "attendance_award_paid"
    closing = _exit_due(ctx)
    if closing is not None:
        clause, facts, source = closing.clause, closing.days, closing.source
        reason = "attendance_award_paid_at_exit"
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
        reason_code=reason,
        rule=f"{rule}:parameters.attendance_award",
        rule_version=version,
        source=source,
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
