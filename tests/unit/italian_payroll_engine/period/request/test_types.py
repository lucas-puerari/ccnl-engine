"""Runtime type specifications for period requests."""

from datetime import date

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.period.request.types import period_field_specs
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize(
    ("field", "allows_none"),
    [
        ("period_id", False),
        ("payment_date", False),
        ("ccnl_id", False),
        ("level_code", False),
        ("level_started_on", True),
        ("ordinary_hours_worked", True),
        ("earlier_ordinary_hours", True),
        ("paid_into_fund_before", True),
        ("paid_holiday_days", True),
        ("hourly_pay_elements", True),
        ("holidays_as_permit", False),
        ("weekly_rest_days", True),
        ("commission", True),
        ("agreed_diaria_average", True),
        ("agreed_diaria_days", True),
        ("shift_premium_average", True),
        ("supplementary_average", True),
        ("prior_year_work_allowances", True),
        ("annual_attendance", True),
        ("qualifying_second_level_paid", True),
        ("thirteenth_presence_average", True),
        ("service_percentage_pay", True),
        ("home_work", True),
        ("thirteenth_shift_months", True),
        ("thirteenth_reduced_ratei", True),
        ("fourteenth_shift_months", True),
        ("ferie_shift_share", True),
        ("piecework_hourly_average", True),
        ("work_pattern", True),
        ("weekly_rest_day", False),
        ("rota", True),
        ("legacy_pay_element", True),
        ("qualifying_shifts", True),
        ("weekly_shifts", True),
        ("sector", True),
        ("prior_year", False),
        ("current_year", True),
        ("pension_fund", True),
        ("tfr_fund", True),
        ("tfr_treasury_fund", True),
        ("contribution_exemption", True),
        ("mothers_exemption", True),
        ("type_b_disadvantaged", True),
        ("type_b_detainee", True),
        ("service_lodging", True),
        ("impatriati", True),
        ("erc_amount", True),
        ("foreign_service", False),
        ("foreign_iis_monthly", True),
        ("meal_voucher_count", True),
        ("meal_voucher_cost", True),
        ("standard_meal_cost", True),
        ("project_paid_ytd", True),
        ("annual_cap_salary", True),
        ("union_dues_amount", True),
        ("prior_extra_month_amount", True),
        ("holiday_company_offset", True),
        ("elastic_clause_allowance", True),
        ("una_tantum_reduced_months", True),
        ("una_tantum_advance", True),
    ],
)
def test_field_spec_names_and_nullability(field: str, allows_none: bool) -> None:
    """Each checked request field has its own correctly named nullability rule."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
    )
    specs = [spec for spec in period_field_specs(request) if spec[0] == field]
    assert len(specs) == 1
    assert specs[0][1] == getattr(request, field)
    assert specs[0][3] is allows_none
