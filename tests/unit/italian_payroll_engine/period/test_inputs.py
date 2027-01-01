"""The weekly rest days of a month input fall in its run month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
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
