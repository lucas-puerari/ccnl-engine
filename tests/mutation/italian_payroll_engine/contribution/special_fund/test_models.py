"""Hand oracle: the rates of a special pension fund in place of the FPLD.

Fondo di quiescenza ex IPOST (INPS circ. 35/2011 p. 3): IVS 23.80 employer
and 8.85 worker in place of 23.81 and 9.19; the CUAF of 0.68 the capogruppo
does not owe (msg. 3193/2020 p. 2); credit 0.35% of the worker; no TFR
deduction of L. 297/1982.  On rates of 28.98 employer (24.71 impiegati) and
9.19 worker: 28.98 - 0.01 - 0.68 = 28.29, impiegati 24.02, worker 8.85.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.special_fund.models import (
    FundAssistance,
    SpecialPensionFund,
    with_special_fund,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.severance.models import TfrIvsDeduction
from tests.mutation.italian_payroll_engine.contribution.builders import inps_year_rules
from tests.unit.italian_payroll_engine.builders import make_domestic_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.sector.models import YearRules

_PROVENANCE = RuleProvenance.model_validate({"status": "assumed", "location": None})


def _fund(**update: object) -> SpecialPensionFund:
    fund = SpecialPensionFund(
        code="IPOST",
        employer_ivs_rate=Decimal("0.2380"),
        employee_ivs_rate=Decimal("0.0885"),
        excluded_employer_rate=Decimal("0.0068"),
        tfr_ivs_deduction=False,
        credit_employee_rate=Decimal("0.0035"),
        assistance=FundAssistance(
            employee_rate=Decimal("0.0040"), base_share=Decimal("0.80")
        ),
        fixed_pay_uplift=Decimal("0.18"),
        provenance=_PROVENANCE,
    )
    return fund.model_copy(update=update)


def _with_deduction() -> YearRules:
    rules = inps_year_rules()
    tfr = rules.tfr.model_copy(
        update={"additional_ivs": TfrIvsDeduction(rate=Decimal("0.005"))}
    )
    return rules.model_copy(update={"tfr": tfr})


def test_the_fund_replaces_the_ivs_and_drops_the_cuaf() -> None:
    """Every employer rate moves by -0.69, the worker rate to 8.85."""
    inps = with_special_fund(inps_year_rules(), _fund()).inps
    assert inps is not None
    assert inps.employee_rate == Decimal("0.0885")
    assert inps.employee_ivs_rate == Decimal("0.0885")
    assert inps.employer_rate == Decimal("0.2829")
    assert inps.employer_ivs_rate == Decimal("0.2380")
    assert inps.employer_rate_by_category[WorkerCategory.IMPIEGATO] == Decimal("0.2402")
    assert inps.public_credit is not None
    assert inps.public_credit.employee_rate == Decimal("0.0035")
    assert inps.public_credit.provenance == _PROVENANCE


def test_the_fixed_term_rates_by_category_move_alike() -> None:
    """A fixed-term employer rate of a category moves by the same delta."""
    rules = inps_year_rules()
    assert rules.inps is not None
    inps = rules.inps.model_copy(
        update={
            "employer_fixed_term_rate_by_category": {
                WorkerCategory.OPERAIO: Decimal("0.2878")
            }
        }
    )
    moved = with_special_fund(rules.model_copy(update={"inps": inps}), _fund()).inps
    assert moved is not None
    rates = moved.employer_fixed_term_rate_by_category
    assert rates[WorkerCategory.OPERAIO] == Decimal("0.2809")


def test_the_tfr_loses_the_deduction_of_the_fpld() -> None:
    """L. 297/1982 art. 3 c. 16 deducts nothing on the ex IPOST fund."""
    assert with_special_fund(_with_deduction(), _fund()).tfr.additional_ivs is None


def test_a_fund_that_owes_the_deduction_keeps_it() -> None:
    """The deduction stays when the fund owes the additional IVS."""
    rules = with_special_fund(_with_deduction(), _fund(tfr_ivs_deduction=True))
    assert rules.tfr.additional_ivs is not None
    assert rules.tfr.additional_ivs.rate == Decimal("0.005")


def test_without_a_credit_rate_no_credit_is_owed() -> None:
    """No credit rate leaves no public credit."""
    inps = with_special_fund(inps_year_rules(), _fund(credit_employee_rate=None)).inps
    assert inps is not None
    assert inps.public_credit is None
    assert inps.employer_rate == Decimal("0.2829")


def test_without_a_fund_or_inps_rates_nothing_changes() -> None:
    """No fund, or the flat domestic contributions, leave the rules alone."""
    rules = inps_year_rules()
    assert with_special_fund(rules, None) is rules
    domestic = make_domestic_year_rules()
    assert with_special_fund(domestic, _fund()) is domestic
