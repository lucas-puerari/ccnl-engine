"""Pay annual loyalty premiums or once-only milestones in a regular run.

The fully employed run chain approximates the enumerated contractual pay
components (ANIEM Art. 45 items 1-14; CNA Art. 48 items 1-12). The caller
states the uninterrupted actual service start when it differs from the hire
date. Only clauses explicitly authorizing dismissal twelfths pay them.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.loyalty.base.rules import (
    award_pay,
    counted_months,
)
from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import BonusEarning, LoyaltyPremiumEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)
_KIND = "loyalty_premium_earning"


@dataclass(frozen=True)
class LoyaltySettlement:
    """The anniversary earning and its additions to the event bases."""

    items: tuple[LoyaltyPremiumEarning | BonusEarning, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()
    amount: Decimal = _ZERO
    taxed: tuple[bool, bool, bool] = (False, False, False)

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return event totals with the policy-selected bases.

        Returns:
            The updated INPS, TFR and IRPEF event totals.
        """
        inps, tfr, irpef = (self.amount if flag else _ZERO for flag in self.taxed)
        return replace(
            totals,
            inps_base=totals.inps_base + inps,
            tfr_base=totals.tfr_base + tfr,
            irpef_base=totals.irpef_base + irpef,
            decisions=totals.decisions + self.decisions,
            issues=totals.issues + self.issues,
        )


def _hourly_pay(ctx: RunContext, clause: LoyaltyPremium, day: date) -> Decimal | None:
    """Return the normal hourly pay the clause values its hours at.

    Returns:
        The monthly normal pay over the divisor of the clause, or of the
        CCNL on ``day``; ``None`` when neither sets one.
    """
    divisor = clause.hourly_divisor
    if divisor is None:
        period = ctx.contract.ccnl.parameters.hourly_divisor.period_at(day)
        divisor = None if period is None else period.value
    if divisor is None:
        return None
    return award_pay(ctx.regular_chain, clause) / divisor


def _award_amount(
    ctx: RunContext, clause: LoyaltyPremium, anniversary: date
) -> Decimal | None:
    """Value monthly or hourly normal wages, or refuse an unknown hourly rate.

    Returns:
        Rounded award, or ``None`` when the hourly divisor is unavailable.
    """
    hours = getattr(clause, "manual_hours", None)
    if ctx.worker_category is WorkerCategory.OPERAIO and hours is not None:
        hourly = _hourly_pay(ctx, clause, anniversary)
        return None if hourly is None else money(hours * hourly)
    return money(clause.months * award_pay(ctx.regular_chain, clause))


def _qualified_before(anniversary: date, qualifying_date: date) -> bool:
    """Return whether the anniversary a year earlier had already qualified.

    A once-only award is paid on the first anniversary on or after the
    qualifying date, never again.

    Returns:
        ``True`` when the previous anniversary was on or after it.
    """
    year = anniversary.year - 1
    previous = anniversary.replace(
        year=year,
        day=min(anniversary.day, calendar.monthrange(year, anniversary.month)[1]),
    )
    return previous >= qualifying_date


def _recognised_milestone(
    ctx: RunContext, clause: LoyaltyPremium, period: EmploymentPeriod
) -> bool:
    """Check whether credited service crosses the threshold during employment.

    Returns:
        ``True`` only in the month the milestone is reached.
    """
    seniority = ctx.request.seniority
    if seniority is None or clause.recurrence != "once":
        return False
    month = ctx.request.period_id.month
    year = ctx.request.period_id.year
    last_day = date(year, month, calendar.monthrange(year, month)[1])
    prior_day = date(year, month, 1) - timedelta(days=1)
    if seniority.as_of > prior_day or (
        period.ended_on is not None and period.ended_on <= prior_day
    ):
        return False
    if period.ended_on is not None:
        last_day = min(last_day, period.ended_on)
    days = (prior_day, last_day)
    before, after = (counted_months(seniority, clause, d) for d in days)
    return before < clause.service_years * 12 <= after


def _actual_anniversary(
    clause: LoyaltyPremium, period: EmploymentPeriod, anniversary: date, month: int
) -> bool:
    """Check the qualifying anniversary of uninterrupted actual service.

    Returns:
        ``True`` if the hire anniversary has reached the service threshold.
    """
    service_start = period.uninterrupted_service_started_on or period.started_on
    qualifying_year = service_start.year + clause.service_years
    qualifying_date = service_start.replace(
        year=qualifying_year,
        day=min(
            service_start.day,
            calendar.monthrange(qualifying_year, service_start.month)[1],
        ),
    )
    return (
        month == period.started_on.month
        and anniversary >= qualifying_date
        and (
            clause.recurrence != "once"
            or not _qualified_before(anniversary, qualifying_date)
        )
    )


def _award_anniversary(
    ctx: RunContext, clause: LoyaltyPremium, period: EmploymentPeriod
) -> date | None:
    """Return the qualifying award date, or none outside the milestone month.

    Returns:
        The anniversary used to value the award, or ``None`` when ineligible.
    """
    month = ctx.request.period_id.month
    year = ctx.request.period_id.year
    recognised = clause.service_basis != "actual"
    anniversary = period.started_on.replace(
        year=year,
        day=min(period.started_on.day, calendar.monthrange(year, month)[1]),
    )
    qualifies = (
        _recognised_milestone(ctx, clause, period)
        if recognised
        else _actual_anniversary(clause, period, anniversary, month)
    )
    end_boundary = date(year, month, 1) if recognised else anniversary
    if not qualifies or (
        period.ended_on is not None and period.ended_on < end_boundary
    ):
        return None
    return anniversary


def _in_cohort(clause: LoyaltyPremium, period: EmploymentPeriod) -> bool:
    """Whether the worker was in service on the cohort day of the clause.

    The earlier of the hire and the start of the counted service decides
    (Consorzi agrari art. 43 cc. 3-4: the earlier employments count).

    Returns:
        ``True`` without a cohort day or when that start is on or before it.
    """
    day = clause.in_service_on
    counted = period.uninterrupted_service_started_on or period.started_on
    return day is None or min(period.started_on, counted) <= day


def loyalty_premium(ctx: RunContext) -> LoyaltySettlement:  # noqa: PLR0911
    """Pay a full monthly award on each qualifying hire anniversary month.

    A once-only milestone pays solely on its qualifying anniversary; eligible
    manual workers receive normal hourly pay times the configured hours unless
    the clause specifies monthly pay. A historical in-service gate requires
    the current employment period to have begun by that date.
    Recognised-service milestones instead pay in the month the caller's
    credited seniority crosses the threshold, including prior employers.
    The run that closes the employment, the regular run of its last month
    or a termination run when that one is not closed, pays what the clause
    owes at the end instead (:func:`.termination.closing_award`).  Without a
    known employment period, or on another kind of run, pay nothing.
    February 29 hires celebrate on February 28 in non-leap years.

    Returns:
        The award and its posting, or an empty settlement.
    """
    clause = ctx.contract.ccnl.parameters.loyalty_premium
    period = ctx.request.employment_period
    if clause is None or period is None or ctx.worker_category not in clause.categories:
        return LoyaltySettlement()
    if (
        clause.subsectors and ctx.request.employer.subsector not in clause.subsectors
    ) or not _in_cohort(clause, period):
        return LoyaltySettlement()
    if clause.levels and ctx.request.level_code not in clause.levels:
        return LoyaltySettlement()
    if ctx.run_kind not in {RunKind.REGULAR, RunKind.TERMINATION}:
        return LoyaltySettlement()
    regular = ctx.run_kind is RunKind.REGULAR
    anniversary = _award_anniversary(ctx, clause, period) if regular else None
    if anniversary is None:
        from italian_payroll_engine.compensation.loyalty.termination.services import (  # noqa: PLC0415
            closing_award,
        )

        return closing_award(ctx, clause, period)
    year = ctx.request.period_id.year
    amount = _award_amount(ctx, clause, anniversary)
    if amount is None:
        return LoyaltySettlement()
    rule, version = _ccnl_rule(ctx.contract.ccnl, year)
    location = clause.provenance.location
    once = getattr(clause, "recurrence", "annual") == "once"
    kind = "bonus_earning" if once else _KIND
    resolution = _require_resolution(ctx.resolver, kind, ctx.policy_context)
    treatment = _treatment_from_resolution(resolution)
    item_id = f"loyalty_premium_{ctx.run_id}"
    payment = ctx.contract.tctx.payment
    item = (BonusEarning if once else LoyaltyPremiumEarning)(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=clause.months,
        amount=amount,
        source=f"Premio di fedeltà: {getattr(location, 'section', '')}",
    )
    entry = _make_entry(
        item_id,
        item_id,
        kind,
        ctx.cp,
        payment,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=resolution.policy_id,
    )
    return LoyaltySettlement(
        items=(item,),
        entries=(entry,),
        decisions=(
            CalculationDecision(
                capability="bonus" if once else "base_salary",
                status=CalculationStatus.FINAL,
                reason_code="loyalty_anniversary",
                rule=f"{rule}:parameters.loyalty_premium",
                rule_version=version,
                source=location,
                inputs={"service_years": str(clause.service_years), "monthly": amount},
                amount=amount,
            ),
        ),
        amount=amount,
        taxed=(treatment.inps, treatment.tfr, treatment.irpef),
    )
