"""Amounts of a run whose employer is not a withholding agent.

See :mod:`~italian_payroll_engine.withholding.agent.rules`: the employer
withholds no IRPEF, surtax or substitute tax and pays no tax credit.  The
taxable income is still tracked year to date, since the worker declares it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.irpef.results import TaxComputation
from italian_payroll_engine.irpef.taxable.services import _PdrSplit, taxable_income
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.withholding.agent.rules import (
    not_withholding_agent_decision,
    not_withholding_agent_decisions,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.contribution.results import ContributionBreakdown
    from italian_payroll_engine.contribution.tfr.services import TfrAccrual
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.pension_fund.rules import PensionContribution

#: No IRPEF computed: no withholding, credit or conguaglio.
_NO_TAX = TaxComputation(
    ordinary_tax=_ZERO,
    trattamento_integrativo=_ZERO,
    withholding_due=_ZERO,
    components=(),
)


def _decisions(inp: _AmountsInput) -> tuple[CalculationDecision, ...]:
    """Return the skipped payroll tax decisions, PdR included when paid.

    Returns:
        One decision per payroll tax capability and one for a PdR routed
        to the substitute tax, which stays ordinary income.
    """
    year = inp.rules.year
    decisions = not_withholding_agent_decisions(year)
    if not inp.event_substitute_base:
        return decisions
    pdr = not_withholding_agent_decision(
        "bonus_pdr",
        year,
        {"eligible_amount": _ZERO, "ordinary_amount": inp.event_substitute_base},
    )
    return (*decisions, pdr)


def untaxed_amounts(
    inp: _AmountsInput,
    breakdown: ContributionBreakdown,
    employee_rate: Decimal,
    tfr: TfrAccrual,
    pension: PensionContribution | None = None,
) -> tuple[_PeriodAmounts, TaxComputation]:
    """Return the amounts of a run that withholds no tax.

    A PdR routed to the substitute tax is ordinary taxable income, since
    no withholding agent applies the substitute rate.

    Returns:
        The amounts, with nil taxes and credits, and an empty tax computation.
    """
    ordinary_pdr = _PdrSplit(
        eligible=_ZERO, excess=inp.event_substitute_base, substitute_tax=_ZERO
    )
    taxable = taxable_income(
        inp, breakdown.employee, employee_rate, ordinary_pdr, pension
    )
    amounts = _PeriodAmounts(
        monthly_gross=inp.monthly_gross,
        inps_employee=breakdown.employee,
        inps_employer=breakdown.employer,
        tfr=tfr,
        period_irpef=_ZERO,
        period_tratt=_ZERO,
        period_surtax=_ZERO,
        period_taxable=taxable.period,
        apart_inps=taxable.apart_inps,
        period_substitute_tax=_ZERO,
        pdr_eligible=_ZERO,
        projected_taxable=taxable.projected,
        decisions=_decisions(inp),
        pension=pension,
        issues=tfr.issues(),
    )
    return amounts, _NO_TAX
