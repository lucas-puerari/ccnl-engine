"""Direct checks for suspension and paid-absence carry of fund cash shares."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.pension_fund.decision.rules import (
    carry_cash,
    cash_rule,
    suspend_cash,
)
from italian_payroll_engine.pension_fund.inputs import PaidAbsenceCashShares
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import PensionFundTerms
from tests.unit.italian_payroll_engine.refusals import assert_refused


def _terms() -> PensionFundTerms:
    """Use a fund with a documented carry and suspension.

    Returns:
        Ordinary terms with a voluntary fixed amount and unequal rates.
    """
    fund = load_ccnl("istruzione-ricerca-aran").parameters.employer_funds[0]
    rate = fund.rate.period_at(date(2026, 3, 1))
    assert rate is not None
    return PensionFundTerms(
        fund=fund,
        rate_period=rate,
        employer_rate=Decimal("0.01"),
        employee_rate=Decimal("0.02"),
        employee_min_rate=Decimal("0.01"),
        tfr_to_fund=True,
        tfr_notional=True,
        enrolled_monthly=Decimal(5),
        rules=ComplementaryPensionRules(
            deduction_cap=Decimal("5164.57"), solidarity_rate=Decimal("0.10")
        ),
    )


@pytest.mark.parametrize("documented", [True, False])
def test_cash_suspension_requires_a_rule_and_keeps_tfr_destination(
    documented: bool,
) -> None:
    """Stop voluntary rates and fixed shares only on an authorised fund."""
    terms = _terms()
    if not documented:
        fund = terms.fund.model_copy(update={"cash_suspension": None})
        terms = replace(terms, fund=fund)
        assert_refused(
            lambda: suspend_cash(terms),
            f"fund {fund.code} does not record cash contribution suspension",
            None,
            "pension_fund",
        )
        return
    stopped = suspend_cash(terms)
    assert (
        stopped.employer_rate == stopped.employee_rate == stopped.enrolled_monthly == 0
    )
    assert stopped.cash_suspended
    assert stopped.tfr_notional
    assert stopped.tfr_to_fund
    assert stopped.fund == terms.fund
    assert cash_rule(stopped) == (
        "cash_contributions_suspended",
        terms.fund.cash_suspension,
    )


def test_paid_absence_carry_marks_the_confirmed_shares() -> None:
    """Carry EUR 10 and 20 in place of the ordinary fixed share."""
    terms = _terms()
    shares = PaidAbsenceCashShares(Decimal(10), Decimal(20))
    carried = carry_cash(terms, shares, regular=True)
    assert carried.carried_shares == shares
    assert carried.enrolled_monthly == 0
    assert cash_rule(carried) == (
        "paid_absence_cash_carried",
        terms.fund.paid_absence_carry,
    )
    assert cash_rule(terms) == (
        "enrolled",
        terms.rate_period.provenance or terms.fund.provenance,
    )


@pytest.mark.parametrize(("regular", "has_rule"), [(False, True), (True, False)])
def test_carry_requires_regular_run_and_documented_rule(
    regular: bool, has_rule: bool
) -> None:
    """A carry cannot be posted on an extra run or invented for a fund."""
    terms = _terms()
    if not has_rule:
        terms = replace(
            terms, fund=terms.fund.model_copy(update={"paid_absence_carry": None})
        )
    shares = PaidAbsenceCashShares(Decimal(0), Decimal(0))
    assert_refused(
        lambda: carry_cash(terms, shares, regular=regular),
        "paid absence carry needs a regular run and a documented fund rule",
        None,
        "pension_fund",
    )
