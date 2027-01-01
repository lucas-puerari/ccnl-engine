"""The weekly rest days of a month input fall in its run month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.exemption.inputs import MothersExemption
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.family.inputs import FamilyComposition
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.severance.provision.models import TfrFundBalance
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)
from tests.unit.italian_payroll_engine.refusals import assert_refused

_MARCH = period(commercio_l4(), 3)


def _with_rest_day(day: date) -> PeriodInput:
    return replace(_MARCH, facts=PeriodFacts(weekly_rest_days=frozenset({day})))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("family_composition", FamilyComposition()),
        ("contributable_hours", ContributableHours(Decimal(12))),
        ("ordinary_hours_worked", ContributableHours(Decimal(10))),
        ("paid_holiday_days", PaidHolidayDays(2)),
        ("commission", CommissionFacts(twelve_month_average=Decimal(500))),
        ("home_work", HomeWorkFacts(Decimal(950), measured_hours=Decimal(80))),
        ("hourly_pay_elements", Decimal("12.50")),
        ("agreed_diaria_average", Decimal("12.50")),
        ("agreed_diaria_days", Decimal(2)),
        ("shift_premium_average", Decimal("12.50")),
        ("supplementary_average", Decimal("12.50")),
        ("thirteenth_presence_average", Decimal("12.50")),
        ("thirteenth_shift_months", 2),
        ("thirteenth_reduced_ratei", Decimal(2)),
        ("fourteenth_shift_months", 2),
        ("service_percentage_pay", Decimal("12.50")),
        ("solidarity_lost_tfr_pay", Decimal("12.50")),
        ("piecework_hourly_average", Decimal("12.50")),
        ("presence_days", 2),
        ("site_presence_days", 2),
        ("allowance_eligible_days", 2),
        ("cash_duty_days", ((Decimal(2), Decimal(8)),)),
        ("holidays_as_permit", ("11-04",)),
        ("meal_voucher_count", 2),
        ("meal_voucher_cost", Decimal(7)),
        ("standard_meal_cost", Decimal(7)),
        ("project_paid_ytd", Decimal("12.50")),
        ("annual_cap_salary", Decimal("12.50")),
        ("foreign_service", True),
        ("foreign_iis_monthly", Decimal("12.50")),
        ("work_province", "IT-RG"),
        ("earlier_ordinary_hours", (Decimal(12),)),
    ],
)
def test_request_preserves_run_facts(field: str, value: object) -> None:
    """The request carries the stated fact rather than its default."""
    facts = replace(_MARCH.facts, **{field: value})  # type: ignore[arg-type]
    request = replace(_MARCH, facts=facts).calculation_request()

    assert getattr(request, field) == value


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("contribution_history", ContributionHistory(date(2001, 9, 1))),
        ("full_time_weekly_hours", WeeklyHours(Decimal(40))),
        ("weekly_rest_day", Weekday.SATURDAY),
        ("tfr_fund", TfrFundBalance(2025, Decimal(8000))),
        ("union_dues_amount", Decimal(12)),
        ("mothers_exemption", MothersExemption(date(2015, 4, 2))),
        ("type_b_disadvantaged", True),
        ("type_b_detainee", True),
        ("impatriati", ImpatriatiRegime(date(2024, 3, 1), minor_child=True)),
        ("qualifying_shifts", True),
        ("legacy_pay_element", True),
        ("weekly_shifts", 2),
        ("fund_opt_ins", frozenset({"fund"})),
        ("funds_joined_before", frozenset({"fund"})),
        ("funds_paid_this_year", frozenset({"fund"})),
        ("paid_into_fund_before", True),
        ("tfr_treasury_fund", True),
        ("prior_extra_month_amount", Decimal("12.50")),
        ("holiday_company_offset", Decimal("12.50")),
        ("una_tantum_advance", Decimal("12.50")),
        ("elastic_clause_allowance", Decimal("12.50")),
    ],
)
def test_request_preserves_employment_facts(field: str, value: object) -> None:
    """Employment facts are carried to the calculation request."""
    employment = replace(_MARCH.employment, **{field: value})  # type: ignore[arg-type]
    request = replace(_MARCH, employment=employment).calculation_request()

    assert getattr(request, field) == value


def test_apprenticeship_uses_hire_day_for_months_elapsed() -> None:
    """A first-day hire counts both months even with a mid-month anchor."""
    employment = replace(
        _MARCH.employment,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        contract_type=Apprentice(months_elapsed=0, months_as_of=date(2026, 1, 15)),
    )
    request = replace(_MARCH, employment=employment).calculation_request()

    assert isinstance(request.contract_type, Apprentice)
    assert request.contract_type.months_elapsed == 2


def test_a_rest_day_of_the_run_month_is_accepted() -> None:
    """The last Sunday of March."""
    accepted = _with_rest_day(date(2026, 3, 29))

    assert accepted.facts.weekly_rest_days == frozenset({date(2026, 3, 29)})


def test_a_rest_day_of_another_month_is_refused() -> None:
    """The error names the field and the day."""
    assert_refused(
        lambda: _with_rest_day(date(2026, 4, 5)),
        "PeriodFacts.weekly_rest_days must be dates in the run month; got "
        "datetime.date(2026, 4, 5)",
        "PeriodFacts.weekly_rest_days",
        "period_input",
    )
