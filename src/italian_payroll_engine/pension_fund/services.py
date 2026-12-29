"""Pension fund contributions of one run and their effect on the taxable."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.fund.models import FundContributionBase
from italian_payroll_engine.pension_fund.rules import (
    contractual_only,
    contribute,
    upcoming_adjustment,
)

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.pension_fund.rules import (
        PensionContribution,
        PensionFundTerms,
    )

_ZERO = Decimal(0)
#: Contributions above the cap need the worker's extra deduction stated.
EXTRA_DEDUCTION_UNKNOWN = CalculationIssue(
    code="pension_fund_extra_deduction_unknown",
    capability="pension_fund_contribution",
    message=(
        "the contributions of the run exceed the deduction cap left: a worker "
        "first employed after 2006 may deduct more (D.Lgs. 252/2005 art. 8 c. "
        "6) and the enrolment does not state it; the ordinary cap is applied; "
        "state PensionFundEnrolment.extra_deduction"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="extra_deduction",
)
#: A fund with a young member rate needs the enrolment to state it.
YOUNG_MEMBER_UNKNOWN = CalculationIssue(
    code="pension_fund_young_member_unknown",
    capability="pension_fund_contribution",
    message=(
        "the fund has a higher employer rate for members enrolled young "
        "(Cometa: before turning 35, after 5 February 2021, orafi after 31 "
        "December 2021) and the enrolment "
        "does not state it: the amounts shown use the base rate; state "
        "PensionFundEnrolment.young_member"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="young_member",
)
#: A fund with a rate for workers insured before 1996 needs the first enrolment.
PRE_1996_UNKNOWN = CalculationIssue(
    code="pension_fund_first_insurance_unknown",
    capability="pension_fund_contribution",
    message=(
        "the fund has an employer rate of its own for a worker first insured "
        "before 1996 (Fondenergia: 2.725% instead of 2.775%) and the employment "
        "does not state the first enrolment: the amounts shown use the rate of "
        "a worker insured after 1995; state Employment.contribution_history"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="contribution_history",
)
#: A fund with a sostegno all'occupazione rate needs the enrolment to state it.
SUPPORT_CONTRACT_UNKNOWN = CalculationIssue(
    code="pension_fund_support_contract_unknown",
    capability="pension_fund_contribution",
    message=(
        "the fund has a lower employer rate for a sostegno all'occupazione "
        "contract and the 24 months after its conversion (DMO art. 70 c. 8: "
        "1.05%) and the enrolment does not state it: the amounts shown use the "
        "base rate; state PensionFundEnrolment.support_contract"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="support_contract",
)
#: A fund with an ERC holder rate needs the employment to state the ERC.
ERC_UNKNOWN = CalculationIssue(
    code="pension_fund_erc_unknown",
    capability="pension_fund_contribution",
    message=(
        "Byblos has a lower employer rate (1.4%) for the holders of the "
        "Elemento di Raccordo Contrattuale of the CCNL grafici editoriali and "
        "the employment does not state it: the amounts shown use the base "
        "rate; state Employment.erc_amount"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="erc_amount",
)
#: A fund with an enrolment fee needs the day the worker joined it.
ENROLLED_ON_UNKNOWN = CalculationIssue(
    code="pension_fund_enrolled_on_unknown",
    capability="pension_fund_contribution",
    message=(
        "the fund charges a fee once at the enrolment, with the first "
        "contribution, and the enrolment does not state when the worker "
        "joined: one who joined at the hiring owes it in this run, whose "
        "amounts leave the fee out; state "
        "PensionFundEnrolment.enrolled_on"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="enrolled_on",
)
#: A fund with a minimum service needs the day of the hiring.
SERVICE_UNKNOWN = CalculationIssue(
    code="pension_fund_service_unknown",
    capability="pension_fund_contribution",
    message=(
        "the fund owes its contributions after months of service with the "
        "employer (Farmacie private art. 81: six) and the request does not "
        "state the hiring: the amounts shown take them as completed; state "
        "Employment.employment_period"
    ),
    status=CalculationStatus.INCOMPLETE,
    cause=IssueCause.CONDITION,
)
#: A fund on a conventional base needs the enrolment to state it.
CONVENTIONAL_BASE_UNKNOWN = CalculationIssue(
    code="pension_fund_conventional_base_unknown",
    capability="pension_fund_contribution",
    message=(
        "the fund computes its rates on a conventional base of the worker "
        "(Previambiente: the 1997 base pay, contingenza and one scatto of the "
        "level) and the enrolment does not state it: the amounts shown leave "
        "the rates out; state PensionFundEnrolment.conventional_base"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="conventional_base",
)


def conventional_base_unknown(terms: PensionFundTerms | None) -> bool:
    """Return whether the fund is on a conventional base the enrolment omits.

    Returns:
        True when the worker is enrolled in a fund on a conventional base
        and the enrolment does not state it.
    """
    conventional = FundContributionBase.CONVENTIONAL
    return (
        terms is not None
        and terms.fund.contribution_base is conventional
        and terms.conventional_base is None
        and terms.employee_rate > 0
    )


def run_pension(inp: _AmountsInput) -> PensionContribution | None:
    """Return the fund contributions of the run, on the base of the fund.

    The base is the one the fund names: the INPS base of the run, the TFR
    base (the recurring gross, the benefits in kind and the events entering
    the TFR, e.g. Fon.Te.) or the contractual minimum (Cometa).  An employee
    rate above the minimum is computed on the base the fund sets for it,
    when it sets one (Cometa: the TFR base).  A fund due on the twelve
    monthly payments alone has a zero base on an extra-month run, and a
    fund due on the pay of the month (``paid_month_only``) on a run without
    pay; neither owes its fixed amount of an enrolled worker there.  The
    enrolment fee the run charges is added to each side.

    The contractual contribution of the CCNL is added to the employer part,
    and is the whole contribution of a worker not enrolled voluntarily.

    Returns:
        ``None`` when the worker is not enrolled and owes no contractual
        contribution.
    """
    deducted = inp.opening.earnings.pension_deducted
    if inp.pension is None:
        if inp.contractual_fund.amount == _ZERO:
            return None
        rules = inp.rules.complementary_pension
        return contractual_only(inp.contractual_fund.amount, rules, deducted)
    terms = inp.pension
    bases = {
        FundContributionBase.INPS_BASE: inp.monthly_gross + inp.event_inps_base,
        FundContributionBase.TFR_BASE: inp.tfr_pay,
        FundContributionBase.CONTRACTUAL_MINIMUM: terms.minimum_base,
        FundContributionBase.CONVENTIONAL: terms.conventional_base or _ZERO,
        FundContributionBase.FIXED_BY_LEVEL: terms.fixed_level_base,
    }
    fund = terms.fund
    fixed = terms.enrolled_monthly
    unpaid = fund.paid_month_only and bases[FundContributionBase.INPS_BASE] <= 0
    if (inp.additional_month and not fund.extra_months) or unpaid:
        bases, fixed = dict.fromkeys(bases, _ZERO), _ZERO
    if inp.home_pension_ern_base is not None:
        bases[FundContributionBase.CONTRACTUAL_MINIMUM] = inp.home_pension_ern_base
    base = bases[fund.contribution_base]
    above = fund.employee_base_above_minimum
    minimum = terms.employee_min_rate
    chosen_more = minimum is not None and terms.employee_rate > minimum
    employee_base = bases[above] if above is not None and chosen_more else None
    contractual = inp.contractual_fund.amount + fixed + terms.fee.employer
    if inp.home_pension_employer_rate is not None:
        terms = replace(terms, employer_rate=inp.home_pension_employer_rate)
    return contribute(
        terms, base, deducted, contractual, employee_base, terms.fee.employee
    )


def projected_adjustment(
    inp: _AmountsInput, pension: PensionContribution | None
) -> Decimal:
    """Return the taxable change of the fund on the slots still to come.

    The recurring gross still to come is taken as their INPS base, as the
    projection of the employee INPS does.  A contractual contribution alone
    stays within the cap: the projection leaves it out.

    Returns:
        Zero when the worker is not enrolled.
    """
    if pension is None or pension.terms is None:
        return _ZERO
    deducted = inp.opening.earnings.pension_deducted + pension.deductible
    return upcoming_adjustment(pension.terms, inp.upcoming_gross, deducted)


def extra_deduction_issue(
    pension: PensionContribution | None,
) -> CalculationIssue | None:
    """Return the missing fact of contributions above the cap left.

    A worker first employed after 2006 may deduct more than the annual cap
    (D.Lgs. 252/2005 art. 8 c. 6), which the withholding agent applies (AdE
    circ. 70/E/2007): the enrolment states it.

    Returns:
        :data:`EXTRA_DEDUCTION_UNKNOWN` when an enrolment that does not
        state it has contributions above the cap left, else ``None``.
    """
    if pension is None or pension.terms is None:
        return None
    if pension.terms.extra_deduction is not None:
        return None
    if pension.deductible >= pension.employer + pension.employee:
        return None
    return EXTRA_DEDUCTION_UNKNOWN
