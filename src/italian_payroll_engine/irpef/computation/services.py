"""Resolve a full-year IRPEF computation with per-component audit trace.

Each component is annotated with a ``rule_id`` (machine-readable) and
``fonte`` (human-readable legal reference) so callers can attribute every
euro of tax to its statutory basis.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.irpef.minimum.rules import minimum_decision
from italian_payroll_engine.irpef.net.rules import net_irpef
from italian_payroll_engine.irpef.results import TaxComputation
from italian_payroll_engine.irpef.rules import DAYS_IN_YEAR
from italian_payroll_engine.irpef.trace.results import (
    annual_items,
    somma_esente_balance,
    somma_esente_items,
)
from italian_payroll_engine.tax_credit.foreign.rules import foreign_tax_credit
from italian_payroll_engine.tax_credit.trattamento_integrativo.rules import (
    resolve_trattamento,
)
from italian_payroll_engine.tax_credit.ulteriore_detrazione.recovery.rules import (
    withhold_with_ulteriore,
)
from italian_payroll_engine.withholding.rules import period_tax

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.irpef.computation.models import (
        AnnualTaxFacts,
        TaxCreditPosition,
        WithholdingPosition,
    )
    from italian_payroll_engine.irpef.net.rules import NetIrpef
    from italian_payroll_engine.irpef.results import TaxLineItem
    from italian_payroll_engine.sector.models import YearRules
    from italian_payroll_engine.tax_credit.recovery.models import (
        InstallmentRun,
        RecoveryPlan,
    )
    from italian_payroll_engine.tax_credit.ulteriore_detrazione.rules import (
        UlterioreSettlement,
    )

_ZERO = Decimal(0)


@dataclass(frozen=True, slots=True)
class TaxResolution:
    """IRPEF computation of a period with the decisions taken on its credit_state.

    Attributes:
        computation: The per-component IRPEF computation.
        recovery_plan: Recovery plan to carry into the next period, or
            ``None`` when no recovery is in progress.
        decisions: One decision per credit whose rules are in force for the
            year: ``ulteriore_detrazione_lavoro`` then
            ``trattamento_integrativo``.
        irpef_net: Net annual IRPEF: gross less the deductions, at least
            zero, less the foreign tax credit of the conguaglio.  The surtax
            is due only when it is positive.
        ulteriore: What the run recognized or recovered of the ulteriore
            detrazione, ``None`` when it is not tracked.
    """

    computation: TaxComputation
    recovery_plan: RecoveryPlan | None
    decisions: tuple[CalculationDecision, ...] = ()
    irpef_net: Decimal = _ZERO
    ulteriore: UlterioreSettlement | None = None


def compute_tax(
    taxable: Decimal,
    rules: YearRules,
    *,
    facts: AnnualTaxFacts,
    withholding: WithholdingPosition,
    credit_state: TaxCreditPosition,
    run: InstallmentRun,
) -> TaxResolution:
    """Compute IRPEF with a per-rule breakdown and the 2026 bonus measures.

    Applies in order:

    1. ``irpef_gross``: Art. 11 TUIR marginal brackets.
    2. ``work_deduction``: Art. 13 co. 1 TUIR (work-income deduction).
    3. ``family_deductions``: Art. 12 TUIR (passed in; computed separately).
    4. ``ulteriore_detrazione``: Art. 1 c. 6 L. 207/2024 (if configured).
    5. ``foreign_tax_credit``: Art. 165 TUIR, from the imposta netta.
    6. ``trattamento_integrativo``: Art. 1 D.L. 3/2020 / L. 207/2024.
    7. ``somma_esente``: L. 207/2024 low-income bonus (if configured).

    The period withholding (``ordinary_tax``) is
    :func:`~italian_payroll_engine.irpef.net.rules.run_withholding`, negative for a
    refund.

    The last withholding slot settles the year. A final employment run
    also settles running credit plans, while an adjustment posts the next
    installment. Only the trattamento integrativo reads substitute income.

    Returns:
        The IRPEF computation with all components, the updated recovery plan
        to carry into the next period's opening state, and one decision per
        credit in force: the ulteriore detrazione and the trattamento
        integrativo, each with its annual amount and the reason it is due
        or not (e.g. ``income_above_upper_threshold``).
    """
    days = min(facts.eligible_work_days, DAYS_IN_YEAR)
    annual, components, decisions = _annual(taxable, rules, facts, days)
    remaining = withholding.remaining_slots
    somma = somma_esente_items(
        taxable, rules, days, facts.external_income, withholding.period
    )
    ordinary_tax, ulteriore = withhold_with_ulteriore(
        annual,
        remaining,
        period_tax(withholding.period, annual, rules),
        opening_irpef_withheld=withholding.opening_irpef_withheld,
        carried_shortfall=withholding.carried_shortfall,
        ulteriore_account=credit_state.ulteriore_account,
        run=run,
        running_plan=credit_state.ulteriore_plan,
        somma=somma_esente_balance(somma, credit_state.somma_paid),
        limit=annual.net - withholding.postponed_irpef,
    )
    if ulteriore is not None:
        decisions.extend(ulteriore.decisions(rules))

    income = taxable + facts.external_income
    period_tratt, next_recovery_plan, tratt_items, tratt_decisions = _trattamento(
        income,
        annual,
        rules,
        credit_state.opening_tratt_ytd,
        remaining,
        credit_state.recovery_plan,
        days,
        run,
    )
    components.extend(tratt_items)
    decisions.extend(tratt_decisions)
    components.extend(somma)

    return TaxResolution(
        TaxComputation(
            ordinary_tax=ordinary_tax,
            trattamento_integrativo=period_tratt,
            # Positive = still owed; negative = refund due to the worker.
            withholding_due=annual.net - withholding.opening_irpef_withheld,
            components=tuple(components),
        ),
        next_recovery_plan,
        tuple(decisions),
        irpef_net=annual.net,
        ulteriore=ulteriore,
    )


def _annual(
    taxable: Decimal,
    rules: YearRules,
    facts: AnnualTaxFacts,
    days: int,
) -> tuple[NetIrpef, list[TaxLineItem], list[CalculationDecision]]:
    """Return the net annual IRPEF after the foreign tax credit, with its trace.

    Returns:
        The net IRPEF, its components and the decisions of the ulteriore
        detrazione, of the art. 13 minimum left to the tax return and of
        the foreign tax credit, each when it applies.
    """
    annual = net_irpef(
        taxable,
        rules,
        family_deductions=facts.family_deductions,
        eligible_work_days=days,
        fixed_term=facts.fixed_term,
        other_income=facts.external_income,
        substitute_income=facts.substitute_income,
    )
    annual = replace(annual, art15=facts.art15)
    credit = foreign_tax_credit(facts.foreign_taxes, taxable, annual, rules)
    if credit is not None:
        annual = replace(annual, foreign_credit=credit.amount)
    components, decisions = annual_items(
        annual, rules, taxable, facts.family_deductions, days
    )
    minimum = minimum_decision(rules, taxable, days, fixed_term=facts.fixed_term)
    if minimum is not None:
        decisions.append(minimum)
    if credit is not None:
        decisions.append(credit.decision)
    return annual, components, decisions


def _trattamento(
    income: Decimal,
    annual: NetIrpef,
    rules: YearRules,
    opening_tratt_ytd: Decimal,
    remaining: int,
    recovery_plan: RecoveryPlan | None,
    eligible_work_days: int,
    run: InstallmentRun,
) -> tuple[
    Decimal,
    RecoveryPlan | None,
    tuple[TaxLineItem, ...],
    tuple[CalculationDecision, ...],
]:
    """Return the trattamento integrativo of the run with its trace.

    ``income`` is the reddito complessivo of the thresholds (D.L. 3/2020
    art. 1 c. 1): this employment plus the other income stated.

    Returns:
        ``(period_tratt, next_plan, components, decisions)``: the signed
        amount of the run, the recovery plan to carry forward, and the line
        item and decision of the credit, each only when there is one.
    """
    period_tratt, component, next_plan, decisions = resolve_trattamento(
        income,
        annual,
        rules,
        opening_tratt_ytd,
        remaining,
        recovery_plan,
        eligible_work_days,
        run=run,
    )
    return (
        period_tratt,
        next_plan,
        () if component is None else (component,),
        decisions,
    )
