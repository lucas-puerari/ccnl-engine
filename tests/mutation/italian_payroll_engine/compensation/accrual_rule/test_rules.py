"""Which clause counts the ratei of a fixed term."""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.compensation.accrual_rule.rules import (
    with_fixed_term_accrual,
)
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.inputs import FixedTerm, Permanent, WorkerCategory
from italian_payroll_engine.year.payment.category.rules import year_ccnl
from tests.unit.italian_payroll_engine.builders import year_plan

_TERME = load_ccnl("aziende-termali-federterme")
_FIXED = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL)


def test_a_fixed_term_follows_its_own_clause() -> None:
    """The clause takes the place of the general one and of each category."""
    general = _TERME.parameters.accrual_rule
    assert general is not None
    by_category = _TERME.model_copy(
        update={
            "parameters": _TERME.parameters.model_copy(
                update={"accrual_rule_by_category": {WorkerCategory.OPERAIO: general}}
            )
        }
    )
    found = with_fixed_term_accrual(by_category, _FIXED).parameters

    assert found.accrual_rule == _TERME.parameters.accrual_rule_fixed_term
    assert found.accrual_rule is not None
    assert found.accrual_rule.comparison is AccrualComparison.WORKING_DAYS_26
    assert found.accrual_rule_by_category == {}
    assert found.additional_months == _TERME.parameters.additional_months


def test_the_others_keep_the_general_clause() -> None:
    """A permanent worker, and a CCNL without a clause of the fixed terms."""
    other = load_ccnl("turismo-federalberghi")

    assert with_fixed_term_accrual(_TERME, Permanent()) is _TERME
    assert with_fixed_term_accrual(other, _FIXED) is other


def test_the_plan_of_the_year_counts_them_alike() -> None:
    """The ratei settled by a year plan follow the clause of the runs."""
    clause = _TERME.parameters.accrual_rule_fixed_term
    plan = year_plan(
        2026,
        "aziende-termali-federterme",
        "5",
        contract_type=_FIXED,
        category=WorkerCategory.OPERAIO,
    )

    assert clause is not None
    assert year_ccnl(_TERME, plan).parameters.accrual_rule == clause
