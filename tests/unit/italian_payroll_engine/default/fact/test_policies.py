"""Classification of the dependant and TFR fund facts left to their defaults."""

from italian_payroll_engine.default.fact.policies import _advances, _dependent
from italian_payroll_engine.default.models import DefaultPolicy, FactEnforcement


def test_an_unstated_dependant_fact_is_reported_by_family_deductions() -> None:
    """The fact and the reason given are the ones classified."""
    default = _dependent("dependants.income", "income of the dependant unknown")
    assert default.policy is DefaultPolicy.REQUIRES_FACT
    assert default.capability == "family_deductions"
    assert default.fact == "dependants.income"
    assert default.enforcement is FactEnforcement.REPORTED
    assert default.reason == "income of the dependant unknown"


def test_an_unstated_fund_field_blocks_the_separate_tax_of_the_tfr() -> None:
    """The reason names the field of the fund and the fact of the blocker."""
    default = _advances("revaluations", "tfr_fund_revaluations")
    assert default.policy is DefaultPolicy.REQUIRES_FACT
    assert default.capability == "termination_tfr"
    assert default.fact == "employment.tfr_fund.revaluations"
    assert default.enforcement is FactEnforcement.REPORTED
    assert default.reason == (
        "unknown revaluations of the fund: the separate tax of a TFR the engine "
        "computes (art. 19 c. 4 TUIR) has a missing_fact tfr_fund_revaluations "
        "blocker"
    )
