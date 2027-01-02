"""Classification of the overtime facts left to their defaults."""

from italian_payroll_engine.default.event.overtime.policies import third_shift_week
from italian_payroll_engine.default.models import DefaultPolicy, FactEnforcement


def test_unstated_third_shift_week_is_a_reported_fact_of_the_asking_feature() -> None:
    """The week of the third shift feeds the feature that asks and is reported."""
    default = third_shift_week("night_work")
    assert default.policy is DefaultPolicy.REQUIRES_FACT
    assert default.capability == "night_work"
    assert default.fact == "event.third_shift_week"
    assert default.enforcement is FactEnforcement.REPORTED
    assert default.reason.startswith("the hour of the other weeks, ")
    assert "the notice third_shift_week_unknown where the CCNL" in default.reason
    assert default.reason.endswith("arts. 25 and 60: the month over 156)")
