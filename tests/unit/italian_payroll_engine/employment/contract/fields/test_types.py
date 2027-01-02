"""Tests for the employment runtime field specifications."""

import pytest

from italian_payroll_engine.employment.contract.fields.types import employment_fields
from italian_payroll_engine.employment.inputs import Employment, Permanent


@pytest.mark.parametrize(
    ("name", "optional"),
    [
        ("contract_type", False),
        ("employment_period", True),
        ("level_started_on", True),
        ("union_dues_from", True),
        ("weekly_hours", True),
        ("full_time_weekly_hours", True),
        ("work_pattern", True),
        ("seniority", True),
        ("contribution_history", True),
        ("pension_fund", True),
        ("prior_extra_month_amount", True),
        ("tfr_fund", True),
        ("tfr_treasury_fund", True),
        ("qualifying_shifts", True),
        ("legacy_pay_element", True),
        ("paid_into_fund_before", True),
        ("weekly_shifts", True),
        ("private_nurse_overtime", True),
        ("contribution_exemption", True),
        ("mothers_exemption", True),
        ("type_b_disadvantaged", True),
        ("type_b_detainee", True),
        ("service_lodging", True),
        ("impatriati", True),
    ],
)
def test_field_specification_names_and_optionality(name: str, optional: bool) -> None:
    """Each runtime specification identifies its employment field and optionality."""
    employment = Employment(ccnl_id="test", level_code="1", contract_type=Permanent())
    fields = employment_fields(employment, (Permanent,))
    matches = [spec for spec in fields if spec[0] == name]
    assert len(matches) == 1
    assert matches[0][1] == getattr(employment, name)
    assert matches[0][3] is optional
