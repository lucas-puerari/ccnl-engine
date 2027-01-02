"""The weekly rest days of a month input fall in its run month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.compensation.attendance.models import AnnualAttendance
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
    MothersExemption,
)
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.duties.inputs import HigherDuties
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.lodging.inputs import (
    LodgingHeating,
    ServiceLodging,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.family.inputs import FamilyComposition
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.severance.provision.models import TfrFundBalance
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.withholding.assistance.inputs import Form730Settlement
from italian_payroll_engine.withholding.schedule.models import (
    WithholdingSchedule,
    WithholdingSlot,
)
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
        ("prior_year_work_allowances", Decimal("12.50")),
        ("thirteenth_presence_average", Decimal("12.50")),
        ("thirteenth_shift_months", 2),
        ("thirteenth_reduced_ratei", Decimal(2)),
        ("fourteenth_shift_months", 2),
        ("ferie_shift_share", Decimal("0.5")),
        ("service_percentage_pay", Decimal("12.50")),
        ("solidarity_lost_tfr_pay", Decimal("12.50")),
        ("piecework_hourly_average", Decimal("12.50")),
        ("presence_days", 2),
        ("site_presence_days", 2),
        ("allowance_eligible_days", 2),
        ("qualifying_second_level_paid", Decimal("12.50")),
        ("qualifying_presence_days", {"ward": Decimal(31)}),
        ("annual_attendance", AnnualAttendance(worked_days=200, protected_days=5)),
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
        ("rota", Rota.FIVE_ONE),
        ("work_pattern", WorkPattern(months=frozenset({3}))),
        ("higher_duties", (HigherDuties("C3", date(2026, 3, 1)),)),
        ("sector", EmploymentSector.PRIVATE),
        ("union_dues_from", date(2026, 1, 1)),
        (
            "contribution_exemption",
            ContributionExemption(ExemptionMeasure.YOUNG, date(2026, 1, 1)),
        ),
        ("service_lodging", ServiceLodging(heating=LodgingHeating.CENTRAL)),
        (
            "personal_withholdings",
            (
                PersonalWithholding(
                    "one",
                    PersonalWithholdingKind.SALARY_ASSIGNMENT,
                    date(2026, 1, 1),
                    date(2026, 2, 1),
                    Decimal(3000),
                    Decimal(250),
                ),
            ),
        ),
        ("tax_returns", (Form730Settlement(date(2026, 1, 1), ()),)),
    ],
)
def test_request_preserves_employment_facts(field: str, value: object) -> None:
    """Employment facts are carried to the calculation request."""
    employment = replace(_MARCH.employment, **{field: value})  # type: ignore[arg-type]
    request = replace(_MARCH, employment=employment).calculation_request()

    assert getattr(request, field) == value


def test_request_preserves_prior_year() -> None:
    """The worker's prior-year income is not replaced by an unknown fact."""
    prior = PriorYearTaxFacts(employment_income=Decimal(30000))
    assert replace(_MARCH, prior_year=prior).calculation_request().prior_year == prior


def test_request_preserves_month_segments() -> None:
    """Terms supplied by year planning remain in the request."""
    segments = (
        MonthSegment(date(2026, 3, 1), "4"),
        MonthSegment(date(2026, 3, 16), "3"),
    )
    assert (
        _MARCH.calculation_request(month_segments=segments).month_segments == segments
    )


@pytest.mark.parametrize(
    ("field", "value", "error_field"),
    [
        *(
            (field, None, f"PeriodInput.{field}")
            for field in (
                "run",
                "employment",
                "employer",
                "facts",
                "prior_year",
                "opening_state",
            )
        ),
        *(
            (field, 42, f"PeriodInput.{field}")
            for field in (
                "run",
                "employment",
                "employer",
                "facts",
                "prior_year",
                "current_year",
                "opening_state",
                "payment_date",
                "planned_payments",
            )
        ),
        ("planned_payments", (42,), "PeriodInput.planned_payments[0]"),
    ],
)
def test_invalid_fields_identify_their_owner(
    field: str, value: object, error_field: str
) -> None:
    """Invalid values identify the public input field and feature."""
    with pytest.raises(InvalidInputError) as error:
        replace(_MARCH, **{field: value})  # type: ignore[arg-type]
    assert error.value.field == error_field
    assert error.value.feature == "period_input"


def test_request_preserves_schedule_and_uncovered_runs() -> None:
    """Year planning facts reach the request unchanged."""
    run_id = PayrollRunId(2026, 3, RunKind.REGULAR)
    payment = PaymentId(run_id, date(2026, 3, 31))
    schedule = WithholdingSchedule(2026, (WithholdingSlot(payment),))
    request = _MARCH.calculation_request(
        withholding_schedule=schedule, uncovered_runs=(run_id,)
    )

    assert request.withholding_schedule == schedule
    assert request.uncovered_runs == (run_id,)


def test_planned_payments_are_stored_as_a_tuple() -> None:
    """A caller's list of planned payments is normalized."""
    payment = PaymentId(PayrollRunId(2026, 4, RunKind.REGULAR), date(2026, 4, 30))
    period_input = replace(
        _MARCH, planned_payments=cast("tuple[PaymentId, ...]", [payment])
    )

    assert period_input.planned_payments == (payment,)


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
