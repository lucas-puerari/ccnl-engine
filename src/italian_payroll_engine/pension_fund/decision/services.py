"""Decision of the pension fund contributions of one run.

Enrolment is voluntary (D.Lgs. 252/2005 art. 1 c. 2), so it is a fact of
the employment:
:class:`~italian_payroll_engine.pension_fund.inputs.PensionFundEnrolment` or
:class:`~italian_payroll_engine.pension_fund.inputs.NoPensionFund`.  An enrolment left
unknown
leaves the contributions undetermined on every CCNL of the private sectors and
the public administration, whether or not the bundle holds its fund: the
decision is incomplete and an issue names the fact.  Domestic work has no fund
of its own (Laborfonds takes the workers of one region), so there an enrolment
not stated is none.  The engine does not infer the
destination of the TFR of a worker who expressed no choice (art. 8 c. 7).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.compensation.hourly.inclusive.rules import all_inclusive
from italian_payroll_engine.compensation.raccordo.services import erc_of
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.fund.contractual.rules import contractual_run
from italian_payroll_engine.fund.universal.rules import contractual_clause
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _apply_extra_month_policy
from italian_payroll_engine.pension_fund.compulsory.rules import beside_compulsory
from italian_payroll_engine.pension_fund.conversion.services import (
    converted_seniority,
)
from italian_payroll_engine.pension_fund.decision.rules import (
    carry_cash,
    cash_rule,
    minimum_extra,
    minimum_left_out,
    paid_named,
    suspend_cash,
)
from italian_payroll_engine.pension_fund.enrolment.fee.services import (
    fee_inputs,
    with_fee,
)
from italian_payroll_engine.pension_fund.enrolment.fixed.services import fixed_share
from italian_payroll_engine.pension_fund.enrolment.rules import check_tfr_only
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.rules import (
    CAPABILITY,
    NOT_ENROLLED,
    resolve_terms,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.pension_fund.rules import (
        PensionContribution,
        PensionFundTerms,
    )
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)
_NOT_IN_BUNDLE = "not_in_bundle"
#: Sectors whose CCNLs have no negotiated pension fund of their own.
_NO_NEGOTIATED_FUND = frozenset({TaxSector.LAVORO_DOMESTICO})
#: Reason code of a run whose enrolment in a fund of the CCNL is unknown.
REQUIRED_FACT_MISSING = "required_fact_missing"
#: Reason code of a run that owes only the contractual contribution.
CONTRACTUAL_ONLY = "contractual_only"
FACT = "pension_fund"
_ONE = Decimal(1)


def pension_terms(ctx: RunContext, event_pay: Decimal) -> PensionFundTerms | None:
    """Return the rates of the fund the worker is enrolled in.

    A fund due on the pay of the month (``paid_month_only``) takes the
    conventional base and the fixed amount of an enrolled worker in the
    share of the month the run pays (:func:`paid_share`).  A worker who
    converted the seniority increments adds their amount, whole, to the
    fixed amount of an enrolled worker; one who confers the TFR alone owes
    no contribution of either side and no fixed amount (``tfr_only``), save
    the increments converted: they left the pay and the employer owes them to
    the fund whatever the worker contributes (Previambiente art. 65 A bis).
    A documented cash suspension stops voluntary shares without changing TFR.

    Args:
        ctx: Context of the run.
        event_pay: Pay the events of the run add or take away, a sick day
            the payslip pays counted as paid.

    Returns:
        ``None`` when the worker is not enrolled or the enrolment is
        unknown.
    """
    enrolment = ctx.request.pension_fund
    if not isinstance(enrolment, PensionFundEnrolment):
        return None
    contract = ctx.contract
    history = ctx.request.contribution_history
    check_tfr_only(contract.ccnl, enrolment)
    terms = resolve_terms(
        contract.ccnl,
        enrolment,
        ctx.worker_category,
        contract.tctx.competence,
        contract.year_rules.complementary_pension,
        apprentice=isinstance(ctx.request.contract_type, Apprentice),
        minimum_base=ctx.chain.base,
        erc_amount=erc_of(ctx),
        level_code=ctx.request.level_code,
        first_enrolled_on=None if history is None else history.first_enrolled_on,
    )
    extra = minimum_extra(ctx.chain, terms.fund)
    if not all_inclusive(contract.ccnl, ctx.request.roles, contract.level.code):
        extra -= minimum_left_out(
            ctx.chain, terms.fund, contract.level, contract.tctx.competence
        )
    terms = replace(terms, minimum_base=terms.minimum_base + extra)
    if terms.fund.paid_month_only:
        terms = _paid_part(terms, paid_share(ctx, event_pay))
    terms = beside_compulsory(ctx, with_fee(ctx, enrolment, terms))
    if enrolment.cash_suspended:
        return suspend_cash(terms)
    if enrolment.paid_absence_cash_shares is not None:
        return carry_cash(
            terms,
            enrolment.paid_absence_cash_shares,
            regular=ctx.run_kind is RunKind.REGULAR,
        )
    fixed = converted_seniority(ctx)
    if not enrolment.tfr_only:
        fixed += terms.enrolled_monthly
        return replace(terms, enrolled_monthly=fixed_share(ctx, terms.fund, fixed))
    return replace(
        terms,
        employer_rate=_ZERO,
        enrolled_monthly=fixed_share(ctx, terms.fund, fixed),
        young_member_unknown=False,
        pre_1996_unknown=False,
        erc_unknown=False,
    )


def with_run_pay(
    ctx: RunContext,
    totals: _EventTotals,
    terms: PensionFundTerms | None,
    windows: tuple[MonthlyPayChain, ...],
) -> PensionFundTerms | None:
    """Return ``terms`` with the contractual minimum the run really pays.

    A fund that follows the events (``minimum_events``) counts its named
    elements alone: the absences take their share off, arrears add to them,
    and the ratei settled with the last pay bring the named elements of the
    extra month.

    Args:
        ctx: Context of the run.
        totals: Totals of the events of the run.
        terms: Terms of the fund, ``None`` without an enrolment.
        windows: The chain each settled extra month is paid at; empty when
            all take the ratei chain of the run.

    Returns:
        ``terms`` unchanged for a fund that does not follow the events.
    """
    if terms is None or not terms.fund.minimum_events:
        return terms
    base = paid_named(
        terms.minimum_base, ctx.tfr_pay, totals.tfr_lost, totals.tfr_arrears
    )
    chains = windows or (ctx.ratei_chain,) * len(ctx.settlements)
    for accrual, chain in zip(ctx.settlements, chains, strict=True):
        paid = _apply_extra_month_policy(chain, accrual.kind.value, accrual.fraction)
        base += paid.base + minimum_extra(paid, terms.fund)
    return replace(terms, minimum_base=base)


def _inputs(pension: PensionContribution) -> dict[str, Decimal | str]:
    terms = pension.terms
    if terms is None:
        return {
            "contractual": pension.contractual,
            "employer": pension.employer,
            "solidarity": pension.solidarity,
            "deductible": pension.deductible,
        }
    minimum = terms.employee_min_rate
    return {
        "fund_code": terms.fund.code,
        "base": pension.base,
        "employer_rate": terms.employer_rate,
        "employee_rate": terms.employee_rate,
        "employee_min_rate": _NOT_IN_BUNDLE if minimum is None else minimum,
        "employer": pension.employer,
        "employee": pension.employee,
        "solidarity": pension.solidarity,
        "deductible": pension.deductible,
        "deduction_cap": terms.rules.deduction_cap,
        "tfr_to_fund": "notional"
        if terms.tfr_to_fund and terms.tfr_notional
        else str(terms.tfr_to_fund).lower(),
        "contractual": pension.contractual,
        "contribution_base": str(terms.fund.contribution_base),
        **({"paid_share": terms.paid_share} if terms.fund.paid_month_only else {}),
        **fee_inputs(terms),
    }


def enrolment_unknown(ctx: RunContext) -> bool:
    """Return whether the run cannot tell whether the worker is enrolled.

    Returns:
        True when the enrolment is not stated, unless the CCNL has no
        negotiated fund of its own: there a member is stated, or is none.
    """
    sector = ctx.contract.ccnl.meta.tax_sector
    return ctx.request.pension_fund is None and sector not in _NO_NEGOTIATED_FUND


def paid_share(ctx: RunContext, event_pay: Decimal) -> Decimal:
    """Return the share of the pay of its month a regular run pays.

    Previambiente art. 65 c. 8: with a paid absence the contribution "è
    commisurato alla retribuzione corrisposta": the gross of the pay chain
    and what the events add or take away (``event_pay``), a sick day the
    payslip pays, by the employer or as an advance of the INPS indemnity,
    counted as paid (maintainer decision of 2026-12-06), so such a month
    is paid in full.

    Returns:
        That pay over the gross of a fully employed regular month, from
        zero to one; one without such a gross.
    """
    regular = ctx.regular_gross
    if regular <= 0:
        return _ONE
    paid = ctx.monthly_gross + event_pay
    return min(max(paid / regular, _ZERO), _ONE)


def _paid_part(terms: PensionFundTerms, share: Decimal) -> PensionFundTerms:
    """Return ``terms`` with the base and the fixed amount in ``share``.

    Returns:
        A copy whose conventional base and fixed amount of an enrolled
        worker are taken in ``share``, the fixed amount rounded to cents.
    """
    base = terms.conventional_base
    return replace(
        terms,
        paid_share=share,
        conventional_base=None if base is None else base * share,
        enrolled_monthly=money(terms.enrolled_monthly * share),
    )


def pension_unresolved(ctx: RunContext) -> bool:
    """Return whether the run cannot determine its fund contributions.

    Returns:
        True when the enrolment is unknown (:func:`enrolment_unknown`) or a
        fact of the contractual contribution is missing.
    """
    return enrolment_unknown(ctx) or contractual_run(ctx).issue is not None


def pension_fund_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of an unknown enrolment.

    Returns:
        An incomplete issue naming ``pension_fund``, or ``None``.
    """
    if not enrolment_unknown(ctx):
        return None
    funds = ", ".join(f.code for f in ctx.contract.ccnl.parameters.employer_funds)
    held = f"pension funds ({funds})" if funds else "a negotiated pension fund"
    return CalculationIssue(
        code="pension_fund_enrolment_unknown",
        capability=CAPABILITY,
        message=(
            f"the CCNL has {held} and the enrolment of the worker is not "
            "stated: the fund contributions and the destination of the TFR "
            "are undetermined, the amounts shown leave them out; state "
            "Employment.pension_fund (NoPensionFund when not enrolled)"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=FACT,
    )


def pension_decision(
    ccnl: CCNL, pension: PensionContribution | None, year: int, *, unknown: bool
) -> CalculationDecision | None:
    """Return the decision recording the pension fund contributions of the run.

    Args:
        ccnl: The applicable CCNL.
        pension: Contributions of the run, ``None`` when not enrolled.
        year: Competence year, the rule version when the CCNL has no ruleset.
        unknown: Whether the enrolment is unknown (:func:`enrolment_unknown`).

    Returns:
        A decision with reason ``enrolled`` and the employer and employee
        contributions as amount; with reason ``not_enrolled`` when the
        worker is stated not enrolled in a fund the CCNL has; with reason
        ``contractual_only`` and its amount when the worker, not enrolled,
        is owed the contractual contribution of the CCNL; an incomplete
        one with reason ``required_fact_missing`` when the enrolment is
        unknown; ``None`` when the CCNL has no fund.
    """
    rule, version = _ccnl_rule(ccnl, year)
    funds = ",".join(f.code for f in ccnl.parameters.employer_funds)
    if unknown:
        return CalculationDecision(
            capability=CAPABILITY,
            status=CalculationStatus.INCOMPLETE,
            reason_code=REQUIRED_FACT_MISSING,
            rule=rule,
            rule_version=version,
            inputs={"funds": funds}
            | ({} if pension is None else {"contractual": pension.contractual}),
        )
    if pension is None:
        if not funds:
            return None
        return CalculationDecision(
            capability=CAPABILITY,
            status=CalculationStatus.FINAL,
            reason_code=NOT_ENROLLED,
            rule=rule,
            rule_version=version,
            inputs={"funds": funds},
        )
    terms = pension.terms
    if terms is None:
        clause, source = contractual_clause(ccnl)
        return CalculationDecision(
            capability=CAPABILITY,
            status=CalculationStatus.FINAL,
            reason_code=CONTRACTUAL_ONLY,
            rule=f"{rule}:{clause}",
            rule_version=version,
            inputs=_inputs(pension),
            source=None if source is None else source.location,
            amount=pension.employer,
        )
    reason, provenance = cash_rule(terms)
    return CalculationDecision(
        capability=CAPABILITY,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=f"{rule}:employer_funds[{terms.fund.code}]",
        rule_version=version,
        inputs=_inputs(pension),
        source=None if provenance is None else provenance.location,
        amount=pension.employer + pension.employee,
    )
