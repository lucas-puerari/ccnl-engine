"""Runtime type specifications for period calculation requests."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.attendance.models import AnnualAttendance
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption as Exemption,
)
from italian_payroll_engine.contribution.exemption.inputs import (
    MothersExemption,
)
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import (
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.employment.lodging.inputs import ServiceLodging
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.pension_fund.inputs import PENSION_FUND_TYPES
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.request.contract.types import contract_field_specs
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact
from italian_payroll_engine.severance.provision.models import TfrFundBalance
from italian_payroll_engine.validators import FieldSpec
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def period_field_specs(request: PeriodCalculationRequest) -> tuple[FieldSpec, ...]:
    """Return the fields an untyped caller may supply with a wrong type.

    Returns:
        One spec per checked field: name, value, types, ``None`` allowed.
    """
    return (
        ("period_id", request.period_id, PeriodId, False),
        ("payment_date", request.payment_date, date, False),
        ("ccnl_id", request.ccnl_id, str, False),
        ("level_code", request.level_code, str, False),
        ("level_started_on", request.level_started_on, date, True),
        ("opening_state", request.opening_state, PeriodState, False),
        *contract_field_specs(request),
        ("weekly_hours", request.weekly_hours, WeeklyHours, True),
        ("contributable_hours", request.contributable_hours, ContributableHours, True),
        (
            "ordinary_hours_worked",
            request.ordinary_hours_worked,
            ContributableHours,
            True,
        ),
        ("earlier_ordinary_hours", request.earlier_ordinary_hours, tuple, True),
        ("paid_into_fund_before", request.paid_into_fund_before, bool, True),
        ("paid_holiday_days", request.paid_holiday_days, PaidHolidayDays, True),
        ("annual_attendance", request.annual_attendance, AnnualAttendance, True),
        ("hourly_pay_elements", request.hourly_pay_elements, Decimal, True),
        ("holidays_as_permit", request.holidays_as_permit, tuple, False),
        ("weekly_rest_days", request.weekly_rest_days, frozenset, True),
        ("agile_work_days", request.agile_work_days, tuple, False),
        ("commission", request.commission, CommissionFacts, True),
        ("agreed_diaria_average", request.agreed_diaria_average, Decimal, True),
        ("agreed_diaria_days", request.agreed_diaria_days, Decimal, True),
        ("shift_premium_average", request.shift_premium_average, Decimal, True),
        ("supplementary_average", request.supplementary_average, Decimal, True),
        (
            "prior_year_work_allowances",
            request.prior_year_work_allowances,
            Decimal,
            True,
        ),
        (
            "thirteenth_presence_average",
            request.thirteenth_presence_average,
            Decimal,
            True,
        ),
        ("service_percentage_pay", request.service_percentage_pay, Decimal, True),
        ("home_work", request.home_work, HomeWorkFacts, True),
        ("thirteenth_shift_months", request.thirteenth_shift_months, int, True),
        ("thirteenth_reduced_ratei", request.thirteenth_reduced_ratei, Decimal, True),
        ("fourteenth_shift_months", request.fourteenth_shift_months, int, True),
        ("ferie_shift_share", request.ferie_shift_share, Decimal, True),
        ("piecework_hourly_average", request.piecework_hourly_average, Decimal, True),
        ("full_time_weekly_hours", request.full_time_weekly_hours, WeeklyHours, True),
        ("work_pattern", request.work_pattern, WorkPattern, True),
        ("weekly_rest_day", request.weekly_rest_day, Weekday, False),
        ("rota", request.rota, Rota, True),
        ("legacy_pay_element", request.legacy_pay_element, bool, True),
        ("qualifying_shifts", request.qualifying_shifts, bool, True),
        ("weekly_shifts", request.weekly_shifts, int, True),
        ("employment_period", request.employment_period, EmploymentPeriod, True),
        ("seniority", request.seniority, SeniorityFact, True),
        ("sector", request.sector, EmploymentSector, True),
        ("prior_year", request.prior_year, PriorYearTaxFacts, False),
        ("current_year", request.current_year, CurrentYearTaxFacts, True),
        ("pension_fund", request.pension_fund, PENSION_FUND_TYPES, True),
        ("tfr_fund", request.tfr_fund, TfrFundBalance, True),
        ("tfr_treasury_fund", request.tfr_treasury_fund, bool, True),
        ("contribution_exemption", request.contribution_exemption, Exemption, True),
        ("mothers_exemption", request.mothers_exemption, MothersExemption, True),
        ("type_b_disadvantaged", request.type_b_disadvantaged, bool, True),
        ("type_b_detainee", request.type_b_detainee, bool, True),
        ("service_lodging", request.service_lodging, ServiceLodging, True),
        ("impatriati", request.impatriati, ImpatriatiRegime, True),
        ("erc_amount", request.erc_amount, Decimal, True),
        ("foreign_service", request.foreign_service, bool, False),
        ("foreign_iis_monthly", request.foreign_iis_monthly, Decimal, True),
        ("meal_voucher_count", request.meal_voucher_count, int, True),
        ("meal_voucher_cost", request.meal_voucher_cost, Decimal, True),
        ("standard_meal_cost", request.standard_meal_cost, Decimal, True),
        (
            "qualifying_second_level_paid",
            request.qualifying_second_level_paid,
            Decimal,
            True,
        ),
        ("project_paid_ytd", request.project_paid_ytd, Decimal, True),
        ("annual_cap_salary", request.annual_cap_salary, Decimal, True),
        ("union_dues_amount", request.union_dues_amount, Decimal, True),
        ("prior_extra_month_amount", request.prior_extra_month_amount, Decimal, True),
        ("holiday_company_offset", request.holiday_company_offset, Decimal, True),
        (
            "elastic_clause_allowance",
            request.elastic_clause_allowance,
            Decimal,
            True,
        ),
        (
            "una_tantum_reduced_months",
            request.una_tantum_reduced_months,
            Decimal,
            True,
        ),
        ("una_tantum_advance", request.una_tantum_advance, Decimal, True),
    )
