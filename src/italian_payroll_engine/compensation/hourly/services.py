"""Percentages a run pays on the ordinary hours worked of an hourly worker.

Each is on the base salary and the allowances it names, as paid on the
hours (``HourlyBasis``), a gross earning (policy
``it/earning/hourly_percentage``) in the INPS, IRPEF and, when
``tfr_relevant``, TFR bases.  One settled with the Cassa Edile (CCNL
edilizia, Allegato D) is taxed on the gross, then ``net_rate`` of the base
is withheld from the net pay as the accrual remitted to the Cassa.  The
IRPEF projection adds them to each regular payment to come.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.compensation.fixed_term.rules import overtime_hours
from italian_payroll_engine.compensation.hourly.absorption.rules import absorbed_hours
from italian_payroll_engine.compensation.hourly.base.rules import (
    overtime_worked_hours,
    percentage_base,
    percentage_due,
    percentage_hourly_base,
)
from italian_payroll_engine.compensation.hourly.models import PercentageSettlement
from italian_payroll_engine.compensation.hourly.postings.services import (
    percentage_postings,
)
from italian_payroll_engine.compensation.hourly.supplementary.rules import (
    supplementary_hours,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.hourly.models import HourlyPercentage
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.withholding.schedule.models import WithholdingSlot

__all__ = [
    "ACCRUED",
    "PAID",
    "PercentageAmount",
    "percentage_decisions",
    "percentage_rules",
    "percentage_settlement",
    "run_percentages",
    "upcoming_percentages",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_KIND = "hourly_percentage_earning"
_ACCRUAL_KIND = "employee_withholding_item"
#: Reason of the decision of a percentage paid to the worker.
PAID = "hourly_percentage_paid"
#: Reason of the decision of a percentage accrued with the Cassa Edile.
ACCRUED = "cassa_edile_accrued"


@dataclass(frozen=True)
class PercentageAmount:
    """One percentage of a run on the hours worked.

    Attributes:
        percentage: The clause of the CCNL.
        base: Base salary and named allowances paid on the hours.
        rate: Rate in force on the competence date.
        amount: Gross earning, ``base`` x ``rate`` to the cent, less ``absorbed``.
        net_rate: Rate accrued with the Cassa Edile, ``None`` for cash.
        accrual: Amount withheld from the pay for the Cassa Edile.
        absorbed: Pay of the rests the shifts of a shorter week absorb.
    """

    percentage: HourlyPercentage
    base: Decimal
    rate: Decimal
    amount: Decimal
    net_rate: Decimal | None = None
    accrual: Decimal = _ZERO
    absorbed: Decimal = _ZERO


def _absorbed(ctx: RunContext, percentage: HourlyPercentage, paid: Decimal) -> Decimal:
    """Return the pay of the annual rests the shifts of the run absorb.

    Returns:
        The absorbed hours at the hour of the base; 0 without hours paid.
    """
    request = ctx.request
    hours = absorbed_hours(percentage.absorbed, request.events, request.roles)
    if not hours or not paid:
        return _ZERO
    return money(percentage_base(ctx.chain, percentage) / paid * hours)


def run_percentages(ctx: RunContext) -> tuple[PercentageAmount, ...]:
    """Return the percentages the run pays on worked and paid-holiday hours.

    Returns:
        One amount per percentage, on the paid hours and the overtime
        hours of a fixed-term worker, or for one of the hours worked only
        its full-time hourly base on the hours worked and every overtime
        hour; none unless paid by stated hours.
    """
    spec = ctx.contract.ccnl.parameters.hourly_pay
    hourly = ctx.proration.hourly
    if spec is None or hourly is None or hourly.hours is None:
        return ()
    chain, day = ctx.chain, ctx.contract.tctx.competence
    extra = overtime_hours(ccnl := ctx.contract.ccnl, ctx.request.events)
    extra += supplementary_hours(ccnl, ctx.request.events)
    paid_hours = hourly.hours + (hourly.holiday_hours or _ZERO)
    scale = (paid_hours + extra) / paid_hours if paid_hours else _ONE
    worked = hourly.hours + overtime_worked_hours(ctx.request.events)
    divisor = ccnl.parameters.hourly_divisor.value_at(day)
    request = ctx.request
    amounts: list[PercentageAmount] = []
    with rule_scope(ruleset=ctx.contract.ccnl.meta.ccnl_id, feature="base_salary"):
        for percentage in spec.percentages:
            if not percentage_due(
                percentage, request.contract_type, day, request.roles
            ):
                continue
            if percentage.worked_hours_only:
                full = ctx.full_time_chain
                rate_of_hour = percentage_hourly_base(full, percentage, divisor, day)
                paid_at_levels = sum(
                    (
                        percentage_hourly_base(x.chain, percentage, x.divisor, day)
                        * x.hours
                        for x in hourly.levels
                    ),
                    _ZERO,
                )
                own = worked - hourly.level_hours
                base = money(rate_of_hour * own + paid_at_levels)
            else:
                base = money(percentage_base(chain, percentage) * scale)
            rate = percentage.rate.value_at(day)
            series = percentage.net_rate
            net = None if series is None else series.value_at(day)
            accrual = _ZERO if net is None else money(base * net)
            absorbed = min(_absorbed(ctx, percentage, paid_hours), money(base * rate))
            amount = money(base * rate) - absorbed
            amounts.append(
                PercentageAmount(percentage, base, rate, amount, net, accrual, absorbed)
            )
    return tuple(amounts)


def percentage_settlement(ctx: RunContext) -> ExtraMonthSettlement:
    """Return the percentages of the run with the bases they enter.

    Returns:
        The earnings and accruals with their ledger entries, the earnings
        added to the bases their policy names; nothing without any.
    """
    amounts = tuple(a for a in run_percentages(ctx) if a.amount > _ZERO)
    if not amounts:
        return ExtraMonthSettlement()
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
    withheld = _require_resolution(ctx.resolver, _ACCRUAL_KIND, ctx.policy_context)
    policies = (resolution.policy_id, withheld.policy_id)
    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    for amount in amounts:
        posted = percentage_postings(ctx, amount, policies)
        items, entries = items + posted[0], entries + posted[1]
    treatment = _treatment_from_resolution(resolution)
    total = sum((a.amount for a in amounts), _ZERO)
    tfr = sum((a.amount for a in amounts if a.percentage.tfr_relevant), _ZERO)
    return ExtraMonthSettlement(
        items=items,
        entries=entries,
        inps_base=total if treatment.inps else _ZERO,
        tfr_base=tfr if treatment.tfr else _ZERO,
        irpef_base=total if treatment.irpef else _ZERO,
    )


def percentage_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Return one ``base_salary`` decision per percentage of the run.

    Returns:
        A decision with reason ``hourly_percentage_paid`` or
        ``cassa_edile_accrued``, its base, rate and accrual; none unless
        the run pays the worker by the hour on stated hours.
    """
    ccnl = ctx.contract.ccnl
    rule, version = _ccnl_rule(ccnl, ctx.contract.tctx.competence.year)
    decisions: list[CalculationDecision] = []
    for amount in run_percentages(ctx):
        clause = amount.percentage
        accrued = clause.settlement is PercentageSettlement.CASSA_EDILE
        inputs: dict[str, Decimal | str] = {
            "settlement": clause.settlement.value,
            "base": amount.base,
            "rate": amount.rate,
            "base_allowances": ",".join(clause.base_allowances) or "none",
        }
        if amount.net_rate is not None:
            inputs |= {"net_rate": amount.net_rate, "accrual": amount.accrual}
        if amount.absorbed:
            inputs["absorbed"] = amount.absorbed
        decisions.append(
            CalculationDecision(
                capability="base_salary",
                status=CalculationStatus.FINAL,
                reason_code=ACCRUED if accrued else PAID,
                rule=f"{rule}:hourly_pay.percentages[{clause.code}]",
                rule_version=version,
                inputs=inputs,
                source=clause.provenance.location,
                amount=amount.amount,
            )
        )
    return tuple(decisions)


def percentage_rules(ctx: RunContext) -> tuple[Rule, ...]:
    """Return the clauses of the percentages the run pays.

    Returns:
        Each clause with its provenance; empty when the run pays none.
    """
    rule = _ccnl_rule(ctx.contract.ccnl, ctx.contract.tctx.competence.year)[0]
    return tuple(
        (
            f"{rule}:hourly_pay.percentages[{a.percentage.code}]",
            a.percentage.provenance,
        )
        for a in run_percentages(ctx)
    )


def upcoming_percentages(
    ccnl: CCNL,
    chain: MonthlyPayChain,
    day: date,
    upcoming: tuple[WithholdingSlot, ...],
    contract_type: object,
    roles: frozenset[str] | None,
) -> Decimal:
    """Return the percentages the regular payments still to come will pay.

    The IRPEF projection values each upcoming slot with the monthly pay
    chain; a worker paid by the hour also earns the percentages on it, as
    on a full month of hours.

    Returns:
        The percentages of ``chain`` times the upcoming regular slots; zero
        for a CCNL that pays no percentage.
    """
    spec = ccnl.parameters.hourly_pay
    percentages = () if spec is None else spec.percentages
    with rule_scope(ruleset=ccnl.meta.ccnl_id, feature="base_salary"):
        monthly = sum(
            (
                money(percentage_base(chain, p) * p.rate.value_at(day))
                for p in percentages
                if percentage_due(p, contract_type, day, roles)
            ),
            _ZERO,
        )
    regular = sum(1 for slot in upcoming if slot.run.run_kind == RunKind.REGULAR)
    return monthly * regular
