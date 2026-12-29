"""Whether the minimo of a run may carry renewal increments, and the outcome.

A run pays the minimo of a table in force on its competence date.  When a
table of the level took effect within the signing window of the renewal
regime, on or before that date, the minimo may include increments of a
renewal signed within the window: the regime is assessed on it by
:func:`~italian_payroll_engine.compensation.renewal_minimum.rules.assess_renewal_minimum`.

When the CCNL lists the renewal and the table before it, the increment is
measured, in the minimo and in the allowances the renewal names
(:mod:`~italian_payroll_engine.compensation.renewal_minimum.allowance.rules`):
:func:`renewal_settlement` takes it out of the ordinary IRPEF base
of the run and posts its substitute tax, for the part inside the pay the
employer bears
(:mod:`~italian_payroll_engine.compensation.renewal_minimum.borne.services`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.renewal_minimum.allowance.rules import (
    allowance_increment,
)
from italian_payroll_engine.compensation.renewal_minimum.rules import (
    RenewalMinimum,
    RenewalMinimumAssessment,
    assess_renewal_minimum,
    pre_renewal_minimum,
    qualifying_renewals,
    renewal_table_from,
)
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import REGIME_CODES
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.regime.requirement.rules import worker_facts_of

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["assess_run", "regular_increment", "renewal_minimum", "renewal_settlement"]

#: Pay item kind the substitute tax on the minimo is posted against.
_KIND = "base_salary"


def renewal_minimum(ctx: RunContext) -> RenewalMinimumAssessment | None:
    """Return the renewal regime on the minimo of the run, as its context holds it.

    Returns:
        :func:`assess_run` of the run, assessed with its context.
    """
    return ctx.renewal


def assess_run(
    ctx: RunContext, *, topped_up: bool = False
) -> RenewalMinimumAssessment | None:
    """Assess the renewal regime on the minimo the run pays.

    Args:
        ctx: The run.
        topped_up: Whether the employer tops up an absence of a worker paid
            by the hour, who has an increment even without an hour worked.

    Returns:
        The assessment, or ``None`` when the employer is not a withholding
        agent (a household employer applies no substitute tax), the regime
        is not in force in the tax year, the run pays no minimo, no table
        of the level took effect within the signing window by the
        competence date, or the CCNL lists its renewals and none signed
        within the window has started yet (its tables in the window are not
        renewals, e.g. an IPCA adjustment).
    """
    regime = ctx.var_pay_rules.rinnovo
    year = ctx.fiscal_year
    minimum = ctx.chain.base
    if not ctx.withholding_agent or not regime.in_force(year):
        return None
    if minimum <= 0 and not topped_up:
        return None
    contract = ctx.contract
    competence = contract.tctx.competence
    series = contract.level.base_salary
    renewals = contract.ccnl.parameters.renewals
    table_from = renewal_table_from(series, regime, competence)
    if table_from is None or (
        renewals and not qualifying_renewals(renewals, regime, competence)
    ):
        return None
    return assess_renewal_minimum(
        regime,
        worker_facts_of(ctx.request, withholding_agent=True),
        year,
        _measured(ctx, ctx.chain, table_from),
    )


def regular_increment(ctx: RunContext) -> Decimal:
    """Return the renewal increment inside the pay of a whole regular month.

    Returns:
        The increment at the hours of the worker, whatever the run pays;
        zero when it cannot be measured.
    """
    competence = ctx.contract.tctx.competence
    return _measured(ctx, ctx.regular_chain, competence).increment or Decimal(0)


def _measured(
    ctx: RunContext, chain: MonthlyPayChain, table_from: date
) -> RenewalMinimum:
    """Measure the renewal increment inside ``chain``.

    Returns:
        The minimo of the chain with its increment and that of the
        allowances the renewals name, ``None`` without the table before and
        for a home worker: the tariffs follow the minimo, which is a part of
        them the run does not know.
    """
    contract = ctx.contract
    competence = contract.tctx.competence
    regime = ctx.var_pay_rules.rinnovo
    renewals = contract.ccnl.parameters.renewals
    series = contract.level.base_salary
    pre = pre_renewal_minimum(
        series,
        renewals,
        regime,
        competence,
        contract.level.code,
        ctx.request.employer.subsector,
    )
    basis = ctx.proration.hourly
    if basis is not None and basis.by_piece:
        return RenewalMinimum(chain.base, table_from, pre_renewal=pre)
    increment = _increment(chain.base, series.value_at(competence), pre)
    if increment is None:
        return RenewalMinimum(chain.base, table_from, pre_renewal=pre)
    covered = qualifying_renewals(renewals, regime, competence)
    named = (entry for renewal in covered for entry in renewal.allowances)
    beside = allowance_increment(chain, increment, named)
    return RenewalMinimum(chain.base, table_from, increment + beside, pre, beside)


def _increment(paid: Decimal, full: Decimal, pre: Decimal | None) -> Decimal | None:
    """Return the renewal increment inside the minimo the run pays.

    The increment of the full-time table (``full`` less ``pre``) is scaled
    like the minimo of the run, part time, proration and extra month alike.

    Returns:
        The increment to the cent, ``None`` without the table before the
        renewal.
    """
    if pre is None or full <= 0:
        return None
    return money(paid * max(full - pre, Decimal(0)) / full)


def renewal_settlement(
    ctx: RunContext, assessment: RenewalMinimumAssessment
) -> ExtraMonthSettlement:
    """Take a taxed renewal increment out of the ordinary IRPEF base.

    Args:
        ctx: The run.
        assessment: Its assessment, on the increment the employer bears.

    Returns:
        The decision, with a negative IRPEF base of the increment and the
        ledger entry of its substitute tax when an increment is taxed.
    """
    decision = assessment.decision
    increment = assessment.taxed_increment
    if not increment:
        return ExtraMonthSettlement(renewal=decision)
    tax = decision.amount or Decimal(0)
    regime = ctx.var_pay_rules.rinnovo
    item_id = f"{regime.regime_id}_minimum_{ctx.run_id}"
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        ctx.contract.tctx.payment,
        AccountKind.SUBSTITUTE_TAX,
        tax,
        remittance_code=REGIME_CODES.get(regime.regime_id),
    )
    return ExtraMonthSettlement(
        entries=(entry,),
        irpef_base=-increment,
        renewal_taxed=increment,
        renewal=decision,
    )
