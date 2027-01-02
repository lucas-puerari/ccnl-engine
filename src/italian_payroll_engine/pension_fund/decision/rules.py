"""Selection of contractual-minimum pay and voluntary cash contributions."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pension_fund.inputs import PENSION_FEATURE

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.fund.models import EmployerFund
    from italian_payroll_engine.pension_fund.inputs import PaidAbsenceCashShares
    from italian_payroll_engine.pension_fund.rules import PensionFundTerms
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "carry_cash",
    "cash_rule",
    "minimum_extra",
    "minimum_left_out",
    "paid_named",
    "suspend_cash",
]

_ZERO = Decimal(0)


def minimum_left_out(
    chain: MonthlyPayChain, fund: EmployerFund, level: Level, day: date
) -> Decimal:
    """Return the base salary a ``CONTRACTUAL_MINIMUM`` base leaves out.

    The share of the base salary ``fund.minimum_leaves_out`` names for the
    level, on the base salary the run pays: a part-time worker, an apprentice
    or a month paid in part leaves out the same share.

    Returns:
        That amount, zero for a level the fund does not name.
    """
    left_out = fund.minimum_leaves_out.get(level.code)
    if left_out is None:
        return _ZERO
    return chain.base * left_out.value_at(day) / level.base_salary.value_at(day)


def minimum_extra(chain: MonthlyPayChain, fund: EmployerFund) -> Decimal:
    """Return the pay a ``CONTRACTUAL_MINIMUM`` base adds to the minimum.

    The allowances ``fund.minimum_allowances`` names, the individual
    elements of the worker when ``fund.minimum_individual`` (Logistica art.
    50: the superminimi) and the seniority increments when
    ``fund.minimum_seniority``, at the amounts the run pays.

    Returns:
        The sum of those elements in the chain of the run.
    """
    named = fund.minimum_allowances
    extra = sum(
        value
        for allowance, value in chain.allowances
        if allowance.code in named or (fund.minimum_individual and allowance.individual)
    )
    return extra + (chain.seniority if fund.minimum_seniority else _ZERO)


def paid_named(
    named: Decimal, tfr_pay: Decimal, lost: Decimal, arrears: Decimal
) -> Decimal:
    """Return the named pay of a month after its absences and arrears.

    An absence takes off the whole TFR pay, so each element, named by the
    fund or not, loses the same share of it.  Arrears are pay of the named
    elements due for an earlier month.

    Args:
        named: Pay of the month in the elements the fund names.
        tfr_pay: TFR pay of the month, the named elements and the others.
        lost: What the absences take off ``tfr_pay``.
        arrears: Arrears in the TFR pay of the run, below zero when recovered.

    Returns:
        The named pay left, from zero, and the arrears.
    """
    kept = max(tfr_pay - lost, _ZERO) / tfr_pay if tfr_pay > 0 else _ZERO
    return named * kept + arrears


def suspend_cash(terms: PensionFundTerms) -> PensionFundTerms:
    """Stop voluntary cash shares without changing membership or TFR.

    Returns:
        The terms with both voluntary rates and the fixed share set to zero.

    Raises:
        InvalidInputError: When the fund has no documented suspension.
    """
    if terms.fund.cash_suspension is None:
        msg = f"fund {terms.fund.code} does not record cash contribution suspension"
        raise InvalidInputError(msg, feature=PENSION_FEATURE)
    return replace(
        terms,
        employer_rate=_ZERO,
        employee_rate=_ZERO,
        enrolled_monthly=_ZERO,
        cash_suspended=True,
    )


def carry_cash(
    terms: PensionFundTerms, shares: PaidAbsenceCashShares, *, regular: bool
) -> PensionFundTerms:
    """Use confirmed prior-month shares once in the regular payroll.

    Returns:
        The terms with the confirmed shares replacing regular cash amounts.

    Raises:
        InvalidInputError: When the fund has no documented carry or the
            run is not regular.
    """
    if not regular or terms.fund.paid_absence_carry is None:
        msg = "paid absence carry needs a regular run and a documented fund rule"
        raise InvalidInputError(msg, feature=PENSION_FEATURE)
    return replace(terms, enrolled_monthly=_ZERO, carried_shares=shares)


def cash_rule(terms: PensionFundTerms) -> tuple[str, RuleProvenance | None]:
    """Identify the cash treatment selected for the member's decision.

    Returns:
        A reason and the provenance of the applied rule.
    """
    if terms.cash_suspended:
        return "cash_contributions_suspended", terms.fund.cash_suspension
    if terms.carried_shares is not None:
        return "paid_absence_cash_carried", terms.fund.paid_absence_carry
    return "enrolled", terms.rate_period.provenance or terms.fund.provenance
