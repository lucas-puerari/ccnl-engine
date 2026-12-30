"""IRPEF withheld on one run: family deductions, the pay period and conguaglio."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.family.services import resolve_family
from italian_payroll_engine.irpef.computation.models import (
    AnnualTaxFacts,
    TaxCreditPosition,
    WithholdingPosition,
)
from italian_payroll_engine.irpef.computation.services import (
    TaxResolution,
    compute_tax,
)
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.tax_credit.art15.rules import art15_deduction
from italian_payroll_engine.tax_credit.trattamento_integrativo.rules import (
    increment_reading_open,
)
from italian_payroll_engine.withholding.rules import PayPeriod

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.family.services import RunFamily
    from italian_payroll_engine.irpef.taxable.services import _Taxable


@dataclass(frozen=True)
class _Irpef:
    """IRPEF of the run with the family deductions it was computed with.

    Attributes:
        tax: Tax computation, recovery plan and decisions of the run.
        family: Art. 12 TUIR deductions of the run, ``None`` without a
            family composition.
    """

    tax: TaxResolution
    family: RunFamily | None


#: Other income can only raise the reddito complessivo of L. 207/2024 art. 1
#: c. 6, so it matters only while the ulteriore detrazione is due.
ULTERIORE_INCOME_UNKNOWN = CalculationIssue(
    code="ulteriore_income_unknown",
    capability="ulteriore_detrazione_lavoro",
    message=(
        "ulteriore_detrazione: the reddito complessivo of L. 207/2024 art. 1 "
        "c. 6 includes the income beyond this employment, which the run does "
        "not know: state it in PeriodInput.current_year (zero included); the "
        "amount shown is computed on this employment alone"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="current_year",
)


def ulteriore_issues(inp: _AmountsInput, irpef: _Irpef) -> tuple[CalculationIssue, ...]:
    """Return the missing income beyond this employment of a due ulteriore.

    Returns:
        :data:`ULTERIORE_INCOME_UNKNOWN` while the ulteriore detrazione is
        due and ``current_year`` of the tax year is not stated, else nothing.
    """
    due = any(
        c.name == "ulteriore_detrazione" and c.amount > _ZERO
        for c in irpef.tax.computation.components
    )
    facts = inp.position.current_year
    if not due or (facts is not None and facts.tax_year == inp.rules.year):
        return ()
    return (ULTERIORE_INCOME_UNKNOWN,)


#: D.L. 3/2020 art. 1 c. 1 names "articoli 12, 13, comma 1": whether the
#: 65 EUR of art. 13 c. 1.1 TUIR count is not settled by a cited source.
TRATTAMENTO_INCREMENT_OPEN = CalculationIssue(
    code="trattamento_increment_reading_open",
    capability="trattamento_integrativo",
    message=(
        "trattamento_integrativo: the credit counts the 65 EUR increment of "
        "art. 13 c. 1.1 TUIR among the deductions of D.L. 3/2020 art. 1 c. 1, "
        "which name art. 13 comma 1 only, and without it the credit would be "
        "lower: no cited source settles the reading"
    ),
    status=CalculationStatus.INCOMPLETE,
    cause=IssueCause.RULE,
)


def trattamento_issues(
    inp: _AmountsInput, irpef: _Irpef
) -> tuple[CalculationIssue, ...]:
    """Return the open reading of the 65 EUR increment, when it decides the credit.

    Returns:
        :data:`TRATTAMENTO_INCREMENT_OPEN` or nothing.
    """
    return tuple(
        TRATTAMENTO_INCREMENT_OPEN
        for d in irpef.tax.decisions
        if d.capability == "trattamento_integrativo"
        and increment_reading_open(d, inp.rules)
    )


def _external_income(inp: _AmountsInput) -> Decimal:
    """Return the reddito complessivo of the tax year beyond this employment.

    Returns:
        The income beyond this employment the somma esente counts, the
        exempt share of the impatriati and researcher regimes included (L.
        207/2024 art. 1 c. 9); zero without the facts of the tax year: the
        somma esente is then computed on this employment alone and flagged
        (c. 4).
    """
    facts = inp.position.current_year
    if facts is None or facts.tax_year != inp.rules.year:
        return _ZERO
    return facts.somma_esente_income


def _art15(inp: _AmountsInput, projected: Decimal) -> Decimal:
    """Return the art. 15 TUIR deduction the conguaglio takes into account.

    Returns:
        Zero outside the conguaglio or without the charges of the year.
    """
    facts = inp.position.current_year
    if not inp.conguaglio or facts is None or facts.tax_year != inp.rules.year:
        return _ZERO
    return art15_deduction(facts.art15_expenses, projected + facts.external_income)


def _substitute_income(inp: _AmountsInput, pdr: Decimal) -> Decimal:
    """Return the pay of the tax year taxed at a substitute rate.

    The renewal increments (L. 199/2025 art. 1 c. 7), the night, holiday and
    shift supplements (c. 10), nurses' overtime and premi di risultato
    (``pdr`` is this run's share): what the state holds, what the run pays
    and the increments still to come.

    Returns:
        The income only the test of the trattamento integrativo counts.
    """
    opening = inp.opening
    paid = (
        opening.earnings.renewal_taxed
        + opening.earnings.nurse_overtime_taxed
        + opening.work_time_regime.used
    )
    return (
        paid + opening.fringe.pdr + pdr + inp.substitute_pay + inp.upcoming_substitute
    )


def _pay_period(
    inp: _AmountsInput, taxable: _Taxable, family: RunFamily | None
) -> PayPeriod:
    """Return the pay of the run as art. 23 c. 2 DPR 600/1973 withholds it.

    The deductions of the period are those of a regular month: the days of
    the month over the days of employment in the year for art. 13 TUIR and
    the ulteriore detrazione, the dependents of the month for art. 12 TUIR.
    A tredicesima, a quattordicesima or an adjustment run takes none
    (``period_days`` is zero).

    Returns:
        The taxable of lett. a) and b), the day share and the art. 12
        deductions of the month.
    """
    days = inp.eligible_work_days
    share = Decimal(inp.period_days) / days if days > 0 else _ZERO
    month_family = (
        _ZERO
        if family is None or not inp.period_days
        else family.deductions.of_month(inp.run_month)
    )
    return PayPeriod(
        regular_taxable=taxable.period - taxable.separate,
        separate_taxable=taxable.separate,
        day_share=share,
        family=month_family,
    )


def withhold_irpef(inp: _AmountsInput, taxable: _Taxable, pdr: Decimal) -> _Irpef:
    """Return the IRPEF of the run.

    The annual deductions are measured on the projected annual taxable
    income; the run withholds on its pay period, the last slot settles the
    year (art. 23 c. 2-3 DPR 600/1973).  ``pdr`` is the premio di risultato
    of the run taxed at the substitute rate.

    Returns:
        The tax resolution and the family deductions it used.
    """
    prior = inp.prior
    projected = taxable.projected + prior.taxable
    family = resolve_family(
        inp.position.family_composition,
        inp.family_deduction_rules,
        inp.position.current_year,
        projected,
        conguaglio=inp.conguaglio,
    )
    opening = inp.opening
    # Net credit = recognized minus already recovered; prevents re-recovering credits
    # that have already been clawed back in previous periods (D.L. 3/2020, art. 1 c. 3).
    net_credit_ytd = (
        opening.trattamento.recognized
        - opening.trattamento.recovered
        + prior.trattamento_paid
    )
    tax = compute_tax(
        projected,
        inp.rules,
        facts=AnnualTaxFacts(
            family_deductions=_ZERO if family is None else family.deductions.total,
            eligible_work_days=inp.eligible_work_days,
            foreign_taxes=inp.foreign_taxes if inp.conguaglio else (),
            fixed_term=inp.fixed_term_in_year,
            external_income=_external_income(inp),
            art15=_art15(inp, projected),
            substitute_income=_substitute_income(inp, pdr),
        ),
        withholding=WithholdingPosition(
            opening_irpef_withheld=opening.tax.irpef
            + inp.deferred_irpef
            + prior.irpef_withheld,
            remaining_slots=inp.withholding.remaining,
            period=_pay_period(inp, taxable, family),
            carried_shortfall=opening.shortfall.irpef,
            postponed_irpef=inp.deferred_irpef,
        ),
        credit_state=TaxCreditPosition(
            opening_tratt_ytd=net_credit_ytd,
            recovery_plan=inp.recovery_plan,
            ulteriore_account=opening.ulteriore_detrazione,
            ulteriore_plan=inp.ulteriore_plan,
            somma_paid=opening.somma_esente.net + inp.prior.somma_esente,
        ),
        run=inp.installment_run,
    )
    return _Irpef(tax=tax, family=family)
