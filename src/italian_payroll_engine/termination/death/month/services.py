"""The survivor payment measured by the wage after death to month-end.

The payment arises solely on termination. L. 153/1969 art. 12 c. 4(b), as
replaced by D.Lgs. 314/1997 art. 6, excludes it from contributions. TUIR
arts. 7(3), 17(1)(a) and 19(2) govern its separate tax with the other
termination indemnities, not the ordinary taxation of accrued wages.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.proration.month.rules import worker_week
from italian_payroll_engine.compensation.proration.rules import payable_days
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution
from italian_payroll_engine.pay_item.severance.models import DeathMonthBalanceItem

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

KIND = "death_month_balance_item"
_PATH = "work_rules.death_month_balance"
_FEATURE = "termination_notice"
_ZERO = Decimal(0)


@dataclass(frozen=True)
class DeathMonthSettlement:
    """The survivor payment, with no additions to the ordinary payroll bases."""

    items: tuple[DeathMonthBalanceItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Carry the audit decisions without adding to taxable or accrual bases.

        Returns:
            The event totals, with the settlement decisions appended.
        """
        return replace(totals, decisions=totals.decisions + self.decisions)


def _units(ctx: RunContext, death: date, last: date) -> tuple[Decimal, Decimal]:
    """Measure the remaining paid time in the worker's ordinary month.

    Returns:
        Scheduled hours after death and in the month if the week is known;
        otherwise contractual pay days and the monthly divisor of 26.
    """
    request = ctx.request
    rest = request.weekly_rest_day.number
    days = request.full_time_week_days
    week = worker_week(request.work_pattern, Decimal(days or 6), days, rest)
    if not week.stated:
        left = payable_days(
            DailyDivisorMethod.BY_26, death + timedelta(days=1), last, rest
        )
        return Decimal(left), Decimal(26)
    hours = tuple(
        week.hours.get(last.replace(day=n).weekday(), _ZERO)
        for n in range(1, last.day + 1)
    )
    return sum(hours[death.day :], _ZERO), sum(hours, _ZERO)


def _death_in_month(ctx: RunContext) -> date | None:
    """Select a death that ends the employment in this closing run.

    Returns:
        The death date, if this run closes the employment in its month and
        no previous run has posted the survivor balance.
    """
    period = ctx.request.employment_period
    if period is None or period.ended_by is not TerminationCause.DEATH:
        return None
    if (
        not ctx.closes_employment
        or ctx.opening.termination.death_month_balance_paid_by is not None
    ):
        return None
    death, month = period.ended_on, ctx.request.period_id
    assert death is not None
    return death if (death.year, death.month) == (month.year, month.month) else None


def death_month_balance(ctx: RunContext) -> DeathMonthSettlement:
    """Pay the month-end balance on top of accrued wages, notice and TFR.

    Returns:
        The separate item only when the agreement owes a positive balance.
    """
    work = ctx.contract.ccnl.work_rules
    rule = None if work is None else work.death_month_balance
    if rule is None:
        return DeathMonthSettlement()
    death = _death_in_month(ctx)
    if death is None:
        return DeathMonthSettlement()
    last = death.replace(day=monthrange(death.year, death.month)[1])
    if death == last:
        return DeathMonthSettlement()
    units, divisor = _units(ctx, death, last)
    amount = money(ctx.regular_gross * units / divisor)
    if not amount:
        return DeathMonthSettlement()
    return _posted(ctx, rule, units, divisor, amount)


def _posted(
    ctx: RunContext,
    rule: RuleProvenance,
    units: Decimal,
    divisor: Decimal,
    amount: Decimal,
) -> DeathMonthSettlement:
    """Post the sum with the separate tax treatment of a termination award.

    Returns:
        The gross cash entry and sourced decision, with tax calculated later.
    """
    resolution = _require_resolution(ctx.resolver, KIND, ctx.policy_context)
    item = DeathMonthBalanceItem(
        item_id=f"death_month_balance_{ctx.run_id}",
        competence_period=ctx.cp,
        payment_date=ctx.contract.tctx.payment,
        quantity=units,
        amount=amount,
        source="Indennità agli aventi diritto — retribuzione fino a fine mese",
    )
    entry = _make_entry(
        f"cash_{item.item_id}",
        item.item_id,
        KIND,
        ctx.cp,
        item.payment_date,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=resolution.policy_id,
    )
    rule_id, version = _ccnl_rule(ctx.contract.ccnl, ctx.request.period_id.year)
    decision = CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="death_month_balance_due",
        rule=f"{rule_id}:{_PATH}",
        rule_version=version,
        inputs={"monthly_wage": ctx.regular_gross, "units": units, "divisor": divisor},
        source=rule.location,
        amount=amount,
    )
    return DeathMonthSettlement((item,), (entry,), (decision,))
