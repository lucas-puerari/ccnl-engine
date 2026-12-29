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
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun
from italian_payroll_engine.tax_credit.trattamento_integrativo.rules import (
    resolve_trattamento,
)
from italian_payroll_engine.tax_credit.ulteriore_detrazione.recovery.rules import (
    withhold_with_ulteriore,
)
from italian_payroll_engine.withholding.rules import NO_PAY, period_tax

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.irpef.net.rules import NetIrpef
    from italian_payroll_engine.irpef.results import TaxLineItem
    from italian_payroll_engine.sector.models import YearRules
    from italian_payroll_engine.tax_credit.account.models import CreditAccount
    from italian_payroll_engine.tax_credit.foreign.inputs import ForeignTaxPaid
    from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
    from italian_payroll_engine.tax_credit.ulteriore_detrazione.rules import (
        UlterioreSettlement,
    )
    from italian_payroll_engine.withholding.rules import PayPeriod

_ZERO = Decimal(0)
#: A run that is neither the last of the employment nor an adjustment.
_ORDINARY_RUN = InstallmentRun()


@dataclass(frozen=True, slots=True)
class TaxResolution:
    """IRPEF computation of a period with the decisions taken on its credits.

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
    opening_irpef_withheld: Decimal = _ZERO,
    opening_tratt_ytd: Decimal = _ZERO,
    remaining_slots: int,
    family_deductions: Decimal = _ZERO,
    recovery_plan: RecoveryPlan | None = None,
    eligible_work_days: int = DAYS_IN_YEAR,
    period: PayPeriod = NO_PAY,
    carried_shortfall: Decimal = _ZERO,
    ulteriore_account: CreditAccount | None = None,
    run: InstallmentRun = _ORDINARY_RUN,
    ulteriore_plan: RecoveryPlan | None = None,
    somma_paid: Decimal | None = None,
    postponed_irpef: Decimal = _ZERO,
    foreign_taxes: tuple[ForeignTaxPaid, ...] = (),
    fixed_term: bool = False,
    external_income: Decimal = _ZERO,
    art15: Decimal = _ZERO,
    substitute_income: Decimal = _ZERO,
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

    Args:
        taxable: Annual IRPEF taxable base (gross - employee INPS).
        rules: Year-specific tax rules.
        opening_irpef_withheld: IRPEF already withheld this year (YTD).
        opening_tratt_ytd: Trattamento integrativo already given this year
            (YTD): the conguaglio recovers what exceeds the annual one.
        remaining_slots: Withholding slots of the tax year not yet paid,
            the run's included; ``1`` on the conguaglio.
        family_deductions: Annual Art. 12 family deductions (computed
            separately by :func:`~...compute_family_deductions`).
        recovery_plan: Recovery plan of the previous closing state, whose
            installment the run posts, or ``None`` when none is running.
        eligible_work_days: Days of employment in the tax year, capped at
            365.  The work deduction, the ulteriore detrazione and the
            trattamento integrativo are proportioned to them ("rapportata
            al periodo di lavoro nell'anno": art. 13 c. 1 TUIR, L. 207/2024
            art. 1 c. 6, D.L. 3/2020 art. 1).
        period: Pay of the run as art. 23 c. 2 DPR 600/1973 withholds it
            before the last slot; :data:`NO_PAY` withholds nothing then.
        carried_shortfall: IRPEF of earlier runs of the tax year that their
            pay did not cover; withheld in full on this run.
        ulteriore_account: YTD account of the ulteriore detrazione, or
            ``None`` not to track it.  On the last slot an excess above 60
            EUR is deferred to ten installments (L. 207/2024 art. 1 c. 7).
        run: The run as a recovery sees it.  On the final run of the
            employment nothing is deferred and every running plan is
            settled; an adjustment run posts the next installment.
        ulteriore_plan: Ulteriore detrazione plan opened by a conguaglio of
            this tax year, whose next installment the run posts.
        somma_paid: Somma esente the worker had this year, net of the
            recovered, ``None`` when the run does not settle it.
        postponed_irpef: Part of ``opening_irpef_withheld`` put off on request.
        foreign_taxes: Foreign taxes paid, credited on the annual IRPEF
            (:mod:`~italian_payroll_engine.tax_credit.foreign.rules`).  The
            caller passes them on the conguaglio only.
        fixed_term: Whether an employment of the year is fixed-term: the
            minimum of the art. 13 deduction is then 1,380 EUR instead of
            690 (c. 1 lett. a) TUIR), proportioned to the days on the
            projection and on the conguaglio alike.
        external_income: Reddito complessivo beyond this employment the worker
            states, zero when none is known: art. 13 TUIR, D.L. 3/2020 art. 1
            c. 1 and L. 207/2024 art. 1 c. 4, 6 and 9 read it.
        art15: Art. 15 TUIR deduction of the conguaglio, zero before it.
        substitute_income: Pay of the year under a substitute tax, which only
            the test of the trattamento integrativo counts.

    Returns:
        The IRPEF computation with all components, the updated recovery plan
        to carry into the next period's opening state, and one decision per
        credit in force: the ulteriore detrazione and the trattamento
        integrativo, each with its annual amount and the reason it is due
        or not (e.g. ``income_above_upper_threshold``).
    """
    days = min(eligible_work_days, DAYS_IN_YEAR)
    annual, components, decisions = _annual(
        taxable,
        rules,
        family_deductions,
        days,
        foreign_taxes,
        fixed_term=fixed_term,
        other_income=external_income,
        art15=art15,
        substitute_income=substitute_income,
    )
    remaining = remaining_slots
    somma = somma_esente_items(taxable, rules, days, external_income, period)
    ordinary_tax, ulteriore = withhold_with_ulteriore(
        annual,
        remaining,
        period_tax(period, annual, rules),
        opening_irpef_withheld=opening_irpef_withheld,
        carried_shortfall=carried_shortfall,
        ulteriore_account=ulteriore_account,
        run=run,
        running_plan=ulteriore_plan,
        somma=somma_esente_balance(somma, somma_paid),
        limit=annual.net - postponed_irpef,
    )
    if ulteriore is not None:
        decisions.extend(ulteriore.decisions(rules))

    income = taxable + external_income
    period_tratt, next_recovery_plan, tratt_items, tratt_decisions = _trattamento(
        income, annual, rules, opening_tratt_ytd, remaining, recovery_plan, days, run
    )
    components.extend(tratt_items)
    decisions.extend(tratt_decisions)
    components.extend(somma)

    return TaxResolution(
        TaxComputation(
            ordinary_tax=ordinary_tax,
            trattamento_integrativo=period_tratt,
            # Positive = still owed; negative = refund due to the worker.
            withholding_due=annual.net - opening_irpef_withheld,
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
    family_deductions: Decimal,
    days: int,
    foreign_taxes: tuple[ForeignTaxPaid, ...],
    *,
    fixed_term: bool,
    other_income: Decimal,
    art15: Decimal,
    substitute_income: Decimal,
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
        family_deductions=family_deductions,
        eligible_work_days=days,
        fixed_term=fixed_term,
        other_income=other_income,
        substitute_income=substitute_income,
    )
    annual = replace(annual, art15=art15)
    credit = foreign_tax_credit(foreign_taxes, taxable, annual, rules)
    if credit is not None:
        annual = replace(annual, foreign_credit=credit.amount)
    components, decisions = annual_items(
        annual, rules, taxable, family_deductions, days
    )
    minimum = minimum_decision(rules, taxable, days, fixed_term=fixed_term)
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
