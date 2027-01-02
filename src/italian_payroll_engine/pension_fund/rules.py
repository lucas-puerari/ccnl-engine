"""Contributions to a complementary pension fund of the CCNL.

Rules, D.Lgs. 252/2005 unless stated:

- the fund is financed by the worker, the employer and the TFR (art. 8
  c. 1) at the rates of the CCNL (art. 8 c. 2), stored as a fraction of the
  base the fund names
  (:class:`~italian_payroll_engine.compensation.models.EmployerFund`);
- the contributions are deductible up to an annual cap (art. 8 c. 4; TUIR
  art. 10 c. 1 lett. e-bis); the employer part beyond it is employment
  income (TUIR art. 51 c. 2 lett. h); the TFR paid does not count;
- the employer contributions, the TFR excluded, bear the INPS solidarity
  contribution (art. 16 c. 1; art. 9-bis D.L. 103/1991) outside the INPS base.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.models import EmployerFund
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pension_fund.enrolment.fee.rules import (
    NO_FEE,
    EnrolmentFeeDue,
)
from italian_payroll_engine.pension_fund.enrolment.rules import (
    check_category,
    checked_minimum,
    employer_series,
    fund_of,
    in_force,
)
from italian_payroll_engine.pension_fund.fixed_base.rules import fixed_level_base
from italian_payroll_engine.pension_fund.inputs import PENSION_FEATURE

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.agreement.validity.rules import ValidityPeriod
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.pension_fund.inputs import (
        PaidAbsenceCashShares,
        PensionFundEnrolment,
    )
    from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules

_ZERO = Decimal(0)

#: Catalog feature of the pension fund contributions.
CAPABILITY = "pension_fund_contribution"

#: Reason code of a run whose worker is not enrolled in a fund of the CCNL.
NOT_ENROLLED = "not_enrolled"


@dataclass(frozen=True)
class PensionFundTerms:
    """Rates of the fund the worker is enrolled in, on the competence date.

    Attributes:
        fund: The fund of the CCNL.
        rate_period: Period of the employer rate in force.
        employer_rate: Employer rate on the base of the fund.
        employee_rate: Employee rate the worker chose.
        employee_min_rate: Minimum employee rate of the CCNL, ``None`` when
            the bundle records none.
        tfr_to_fund: Whether the TFR accrued is paid to the fund.
        tfr_share: The share of it paid to the fund.
        tfr_notional: Whether the TFR conferred stays a notional accrual
            (public administrations: INPS Gestione Dipendenti Pubblici
            accrues it and pays it to the fund at the termination).
        rules: Deduction cap and solidarity rate of the tax year.
        minimum_base: Contractual minimum of the run, the base of a fund
            on the contractual minimum.
        young_member_unknown: Whether the fund has a young member rate the
            enrolment does not state: the base rate is used.
        pre_1996_unknown: The same for a worker first insured before 1996,
            whose first enrolment the employment does not state.
        support_contract_unknown: The same for a sostegno all'occupazione.
        erc_unknown: Whether the fund has an ERC holder rate and the
            employment does not state the ERC: the base rate is used.
        conventional_base: Base of a fund on a conventional base, stated by
            the enrolment; ``None`` when not stated.
        enrolled_monthly: Fixed employer amount of an enrolled worker.
        fixed_level_base: Historical fixed base of the worker's level, if set.
        extra_deduction: Deduction above the cap the worker states, if any.
        paid_share: Share of the pay of its month the run pays, which a fund
            due on the pay of the month (``paid_month_only``) applies to
            ``conventional_base`` and ``enrolled_monthly``; one otherwise.
        fee: The enrolment fee the run charges, or its unknown day.
        service_unknown: Whether the fund asks for a service not stated.
        cash_suspended: Whether the fund suspended the voluntary cash shares.
        carried_shares: Previous regular cash shares due during a paid absence.
    """

    fund: EmployerFund
    rate_period: ValidityPeriod
    employer_rate: Decimal
    employee_rate: Decimal
    employee_min_rate: Decimal | None
    tfr_to_fund: bool
    rules: ComplementaryPensionRules
    tfr_share: Decimal = Decimal(1)
    tfr_notional: bool = False
    minimum_base: Decimal = _ZERO
    young_member_unknown: bool = False
    pre_1996_unknown: bool = False
    support_contract_unknown: bool = False
    erc_unknown: bool = False
    conventional_base: Decimal | None = None
    enrolled_monthly: Decimal = _ZERO
    fixed_level_base: Decimal = _ZERO
    extra_deduction: Decimal | None = None
    paid_share: Decimal = Decimal(1)
    fee: EnrolmentFeeDue = NO_FEE
    service_unknown: bool = False
    cash_suspended: bool = False
    carried_shares: PaidAbsenceCashShares | None = None


@dataclass(frozen=True)
class PensionContribution:
    """Contributions of one run to the fund.

    Attributes:
        terms: Rates they were computed with, ``None`` for the contractual
            contribution of a worker not enrolled voluntarily.
        base: Base of the fund for the run.
        employer: Employer contribution, the contractual one included.
        employee: Employee contribution, withheld from the pay.
        solidarity: INPS solidarity contribution on ``employer``.
        deductible: Part of ``employer + employee`` deducted from the
            taxable income of the run, within the cap left.
        contractual: Fixed contribution the CCNL owes the fund for every
            worker
            (:class:`~italian_payroll_engine.fund.models.ContractualFundContribution`),
            part
            of ``employer``.
    """

    terms: PensionFundTerms | None
    base: Decimal
    employer: Decimal
    employee: Decimal
    solidarity: Decimal
    deductible: Decimal
    contractual: Decimal = _ZERO

    @property
    def taxable_adjustment(self) -> Decimal:
        """Change of the taxable income of the run due to the fund.

        The employer part enters the income and the deductible part leaves
        it: within the cap the change is minus the employee part.
        """
        return self.employer - self.deductible


def resolve_terms(
    ccnl: CCNL,
    enrolment: PensionFundEnrolment,
    category: WorkerCategory | None,
    day: date,
    rules: ComplementaryPensionRules | None,
    *,
    apprentice: bool,
    minimum_base: Decimal = _ZERO,
    erc_amount: Decimal | None = None,
    level_code: str | None = None,
    first_enrolled_on: date | None = None,
) -> PensionFundTerms:
    """Return the rates of the enrolment on ``day``.

    A sostegno all'occupazione contract stated by the enrolment pays its
    rate; an apprentice, the apprentice rate of the fund when it sets one; a
    young member stated by the enrolment, the young member rate; a worker
    first insured before 1996, the rate the fund sets for them; a holder
    of the ERC (``erc_amount`` above zero), the ERC holder rate; an employee
    rate that reaches a tier, the employer rate of the highest such tier.

    Returns:
        The terms of the fund for the run.

    Raises:
        InvalidInputError: When the fund is not in the CCNL, excludes the
            worker category or has no rate on ``day``, when the employee
            rate is below the CCNL minimum, or when the tax year has no
            complementary pension rules.
    """
    fund = fund_of(ccnl, enrolment.fund_code)
    check_category(fund, category)
    employer = in_force(
        employer_series(
            fund,
            enrolment,
            apprentice=apprentice,
            erc=erc_amount,
            first_enrolled_on=first_enrolled_on,
        ),
        day,
    )
    if employer is None:
        msg = f"pension fund {fund.code} has no employer rate on {day}"
        raise InvalidInputError(msg, feature=PENSION_FEATURE)
    min_rate = checked_minimum(fund, enrolment, day)
    if rules is None:
        msg = f"no complementary pension rules for the tax year of {day}"
        raise InvalidInputError(msg, feature=PENSION_FEATURE)
    fixed = in_force(fund.enrolled_monthly, day)
    return PensionFundTerms(
        fund=fund,
        rate_period=employer[0],
        employer_rate=employer[1],
        employee_rate=enrolment.employee_rate,
        employee_min_rate=min_rate,
        tfr_to_fund=enrolment.tfr_to_fund,
        tfr_share=enrolment.tfr_share,
        tfr_notional=ccnl.meta.tax_sector is TaxSector.PUBBLICA_AMMINISTRAZIONE,
        rules=rules,
        minimum_base=minimum_base,
        young_member_unknown=fund.young_member_rate is not None
        and enrolment.young_member is None,
        pre_1996_unknown=fund.pre_1996_rate is not None and first_enrolled_on is None,
        support_contract_unknown=fund.support_contract_rate is not None
        and enrolment.support_contract is None,
        erc_unknown=fund.erc_holder_rate is not None and erc_amount is None,
        conventional_base=enrolment.conventional_base,
        enrolled_monthly=_ZERO if fixed is None else fixed[1],
        fixed_level_base=fixed_level_base(fund, level_code, day),
        extra_deduction=enrolment.extra_deduction,
    )


def contribute(
    terms: PensionFundTerms,
    base: Decimal,
    deducted_ytd: Decimal,
    contractual: Decimal = _ZERO,
    employee_base: Decimal | None = None,
    employee_fixed: Decimal = _ZERO,
) -> PensionContribution:
    """Return the contributions of a run on the base ``base`` of the fund.

    Args:
        terms: Rates of the enrolment.
        base: Base of the fund for the run.
        deducted_ytd: Contributions already deducted this tax year.
        contractual: Contractual contribution of the CCNL, added to the
            employer part.
        employee_base: Base of the employee rate when it is not ``base``.
        employee_fixed: Fixed worker amount added to the employee part.

    Returns:
        Employer, employee and solidarity contributions and the part
        deducted within the cap left.
    """
    carry = terms.carried_shares
    if carry is None:
        employer_share = money(base * terms.employer_rate)
        employee_base = base if employee_base is None else employee_base
        employee_share = money(employee_base * terms.employee_rate)
    else:
        employer_share, employee_share = money(carry.employer), money(carry.employee)
    employer = employer_share + contractual
    employee = employee_share + employee_fixed
    return _contribution(
        terms, terms.rules, base, (employer, employee, contractual), deducted_ytd
    )


def contractual_only(
    amount: Decimal, rules: ComplementaryPensionRules | None, deducted_ytd: Decimal
) -> PensionContribution:
    """Return the contractual contribution of a worker not enrolled voluntarily.

    Returns:
        The contractual contribution as employer part, its solidarity and
        the part deducted within the cap left.

    Raises:
        InvalidInputError: When the tax year has no complementary pension
            rules.
    """
    if rules is None:
        msg = "no complementary pension rules for the tax year of the run"
        raise InvalidInputError(msg, feature=PENSION_FEATURE)
    return _contribution(None, rules, _ZERO, (amount, _ZERO, amount), deducted_ytd)


def _contribution(
    terms: PensionFundTerms | None,
    rules: ComplementaryPensionRules,
    base: Decimal,
    amounts: tuple[Decimal, Decimal, Decimal],
    deducted_ytd: Decimal,
) -> PensionContribution:
    employer, employee, contractual = amounts
    extra = _ZERO if terms is None else terms.extra_deduction or _ZERO
    headroom = max(_ZERO, rules.deduction_cap + extra - deducted_ytd)
    return PensionContribution(
        terms=terms,
        base=base,
        employer=employer,
        employee=employee,
        solidarity=money(employer * rules.solidarity_rate),
        deductible=min(employer + employee, headroom),
        contractual=contractual,
    )


def upcoming_adjustment(
    terms: PensionFundTerms, upcoming_base: Decimal, deducted: Decimal
) -> Decimal:
    """Return the taxable change of the fund on the runs still to come.

    Args:
        terms: Rates of the enrolment.
        upcoming_base: INPS base projected on the runs still to come.
        deducted: Contributions deducted up to and including this run.

    Returns:
        The employer part less the part deductible within the cap left.
    """
    upcoming = contribute(replace(terms, carried_shares=None), upcoming_base, deducted)
    return upcoming.taxable_adjustment
