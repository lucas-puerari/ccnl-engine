"""Amounts of one run: contributions, taxable, IRPEF and surtax in sequence."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.contribution.exemption.mothers.services import (
    with_mother_exemption,
)
from italian_payroll_engine.contribution.exemption.social.services import (
    with_social_relief,
)
from italian_payroll_engine.contribution.services import (
    AGRICULTURAL_ZONE_UNKNOWN,
    CIGS_INDOTTO_UNKNOWN,
    CUAF_EXEMPTION_UNKNOWN,
    FIS_REDUCTION_UNKNOWN,
    run_contributions,
)
from italian_payroll_engine.contribution.tfr.services import tfr_accrual
from italian_payroll_engine.decision.rules import pdr_decision
from italian_payroll_engine.end_of_service.services import (
    end_of_service_issue,
    life_insurance_issue,
)
from italian_payroll_engine.fund.assistance.rules import run_assistance
from italian_payroll_engine.irpef.prior.rules import prior_decision
from italian_payroll_engine.irpef.services import (
    trattamento_issues,
    ulteriore_issues,
    withhold_irpef,
)
from italian_payroll_engine.irpef.taxable.services import (
    pdr_split,
    taxable_income,
)
from italian_payroll_engine.pension_fund.services import (
    CONVENTIONAL_BASE_UNKNOWN,
    ENROLLED_ON_UNKNOWN,
    ERC_UNKNOWN,
    PRE_1996_UNKNOWN,
    SERVICE_UNKNOWN,
    SUPPORT_CONTRACT_UNKNOWN,
    YOUNG_MEMBER_UNKNOWN,
    conventional_base_unknown,
    extra_deduction_issue,
    run_pension,
)
from italian_payroll_engine.regime.impatriati.validators import IMPATRIATI_CHILD_UNKNOWN
from italian_payroll_engine.severance.relief.services import (
    with_tfr_compensation,
)
from italian_payroll_engine.surtax.rules import run_surtax
from italian_payroll_engine.withholding.agent.services import untaxed_amounts

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.contribution.results import ContributionBreakdown
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.irpef.results import TaxComputation
    from italian_payroll_engine.irpef.services import _Irpef
    from italian_payroll_engine.irpef.taxable.services import _PdrSplit
    from italian_payroll_engine.surtax.rules import RunSurtax
    from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan


def _decisions(
    inp: _AmountsInput, pdr: _PdrSplit, irpef: _Irpef, surtax: RunSurtax
) -> tuple[CalculationDecision, ...]:
    """Return the tax decisions of the run, the surtax ones last.

    Returns:
        Family deductions, PdR, IRPEF and surtax decisions, when taken.
    """
    return tuple(
        d
        for d in (
            None if irpef.family is None else irpef.family.decision(),
            pdr_decision(
                pdr.net,
                pdr.eligible,
                pdr.substitute_tax,
                inp.pdr_rules,
                inp.rules.year,
            ),
            *irpef.tax.decisions,
            prior_decision(inp.prior, inp.rules.year),
            *surtax.all_decisions,
        )
        if d is not None
    )


def _pension_flags(inp: _AmountsInput) -> tuple[tuple[CalculationIssue, bool], ...]:
    pension = inp.pension
    if pension is None:
        return ()
    return (
        (YOUNG_MEMBER_UNKNOWN, pension.young_member_unknown),
        (PRE_1996_UNKNOWN, pension.pre_1996_unknown),
        (SUPPORT_CONTRACT_UNKNOWN, pension.support_contract_unknown),
        (ERC_UNKNOWN, pension.erc_unknown),
        (ENROLLED_ON_UNKNOWN, pension.fee.unknown),
        (SERVICE_UNKNOWN, pension.service_unknown),
    )


def _inps_flags(inp: _AmountsInput) -> tuple[tuple[CalculationIssue, bool], ...]:
    inps = inp.rules.inps
    return (
        ()
        if inps is None
        else (
            (FIS_REDUCTION_UNKNOWN, inps.fis_reduction_open),
            (CUAF_EXEMPTION_UNKNOWN, inps.cuaf_exemption_open),
            (AGRICULTURAL_ZONE_UNKNOWN, inps.zone_reduction_open),
            (CIGS_INDOTTO_UNKNOWN, inps.cigs_indotto_open),
        )
    )


def _issues(inp: _AmountsInput, irpef: _Irpef) -> tuple[CalculationIssue, ...]:
    family = () if irpef.family is None else irpef.family.issues()
    pension = tuple(issue for issue, open_ in _pension_flags(inp) if open_)
    inps = tuple(issue for issue, open_ in _inps_flags(inp) if open_)
    conventional = conventional_base_unknown(inp.pension)
    contractual = inp.contractual_fund.issue
    public = end_of_service_issue(inp)
    life = life_insurance_issue(inp)
    regime = inp.impatriati
    child = (
        regime is not None
        and regime.minor_child is None
        and regime.applies_in(inp.rules.year)
    )
    return (
        family
        + ulteriore_issues(inp, irpef)
        + trattamento_issues(inp, irpef)
        + (() if contractual is None else (contractual,))
        + pension
        + ((CONVENTIONAL_BASE_UNKNOWN,) if conventional else ())
        + (() if public is None else (public,))
        + (() if inp.public.regime_notice is None else (inp.public.regime_notice,))
        + (() if life is None else (life,))
        + inps
        + ((IMPATRIATI_CHILD_UNKNOWN,) if child else ())
    )


def _compute_amounts(
    inp: _AmountsInput,
) -> tuple[_PeriodAmounts, ContributionBreakdown, TaxComputation, RecoveryPlan | None]:
    """Resolve all monetary amounts for the period from gross, events and YTD state.

    The annual taxable income is projected as the opening YTD taxable, plus
    this run, plus ``upcoming_gross`` for the withholding slots still to
    come (net of employee INPS at the current rate).  On the last slot
    ``upcoming_gross`` is zero, so the projection equals the final taxable
    income and the conguaglio settles on it.

    Returns:
        ``(_PeriodAmounts, ContributionBreakdown, TaxComputation, RecoveryPlan | None)``
        with all rounded monetary quantities, the per-component INPS breakdown,
        the per-rule IRPEF computation, and the updated recovery plan (if any).
        An employer that is not a withholding agent computes no tax: its
        amounts carry only contributions, TFR and taxable income.
    """
    breakdown, employee_rate = run_contributions(inp)
    breakdown = with_mother_exemption(inp.mother_cap, breakdown)
    breakdown = with_social_relief(inp.social_relief, breakdown)
    tfr = tfr_accrual(inp, breakdown)
    breakdown = with_tfr_compensation(inp, breakdown, tfr)
    pension = run_pension(inp)
    # The extra months carry no hours of their own: their pay is spread over
    # the hours of the year, as for the INPS contributions (run_contributions).
    hours = Decimal(0) if inp.additional_month else inp.contributable_hours
    assistance = run_assistance(inp.assistance, hours)
    if not inp.withholding_agent:
        untaxed, no_tax = untaxed_amounts(inp, breakdown, employee_rate, tfr, pension)
        return replace(untaxed, assistance=assistance), breakdown, no_tax, None
    pdr = pdr_split(inp, breakdown.employee, employee_rate)
    taxable = taxable_income(inp, breakdown.employee, employee_rate, pdr, pension)
    irpef = withhold_irpef(inp, taxable, pdr.eligible)
    tax_comp = irpef.tax.computation
    surtax = run_surtax(inp, taxable.projected + inp.prior.taxable, irpef.tax.irpef_net)
    amounts = _PeriodAmounts(
        monthly_gross=inp.monthly_gross,
        inps_employee=breakdown.employee,
        inps_employer=breakdown.employer,
        tfr=tfr,
        period_irpef=tax_comp.ordinary_tax,
        period_tratt=tax_comp.trattamento_integrativo,
        period_surtax=surtax.due,
        period_taxable=taxable.period,
        apart_inps=taxable.apart_inps,
        period_substitute_tax=pdr.substitute_tax,
        pdr_eligible=pdr.eligible,
        projected_taxable=taxable.projected,
        surtax=surtax,
        ulteriore=irpef.tax.ulteriore,
        decisions=_decisions(inp, pdr, irpef, surtax),
        pension=pension,
        issues=_issues(inp, irpef)
        + tfr.issues()
        + tuple(i for i in (extra_deduction_issue(pension),) if i is not None),
        assistance=assistance,
        prior_irpef_withheld=inp.prior.irpef_withheld,
        prior_trattamento_paid=inp.prior.trattamento_paid,
    )
    return amounts, breakdown, tax_comp, irpef.tax.recovery_plan
