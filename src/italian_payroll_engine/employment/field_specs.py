"""Runtime type specifications for the employment relationship."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption as Exemption,
)
from italian_payroll_engine.contribution.exemption.inputs import (
    MothersExemption,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.lodging.inputs import ServiceLodging
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.pension_fund.inputs import PENSION_FUND_TYPES
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.seniority.inputs import SeniorityFact
from italian_payroll_engine.severance.provision.models import TfrFundBalance
from italian_payroll_engine.validators import FieldSpec

if TYPE_CHECKING:
    from italian_payroll_engine.employment.inputs import Employment


def employment_fields(
    employment: Employment, contract_types: tuple[type, ...]
) -> tuple[FieldSpec, ...]:
    """List the runtime-checked fields of the employment.

    Returns:
        Name, value, accepted types and optionality of each field.
    """
    e = employment
    return (
        ("contract_type", e.contract_type, contract_types, False),
        ("employment_period", e.employment_period, EmploymentPeriod, True),
        ("level_started_on", e.level_started_on, date, True),
        ("union_dues_from", e.union_dues_from, date, True),
        ("weekly_hours", e.weekly_hours, WeeklyHours, True),
        ("full_time_weekly_hours", e.full_time_weekly_hours, WeeklyHours, True),
        ("work_pattern", e.work_pattern, WorkPattern, True),
        ("seniority", e.seniority, SeniorityFact, True),
        ("contribution_history", e.contribution_history, ContributionHistory, True),
        ("pension_fund", e.pension_fund, PENSION_FUND_TYPES, True),
        ("prior_extra_month_amount", e.prior_extra_month_amount, Decimal, True),
        ("tfr_fund", e.tfr_fund, TfrFundBalance, True),
        ("tfr_treasury_fund", e.tfr_treasury_fund, bool, True),
        ("qualifying_shifts", e.qualifying_shifts, bool, True),
        ("legacy_pay_element", e.legacy_pay_element, bool, True),
        ("paid_into_fund_before", e.paid_into_fund_before, bool, True),
        ("weekly_shifts", e.weekly_shifts, int, True),
        ("private_nurse_overtime", e.private_nurse_overtime, bool, True),
        ("contribution_exemption", e.contribution_exemption, Exemption, True),
        ("mothers_exemption", e.mothers_exemption, MothersExemption, True),
        ("type_b_disadvantaged", e.type_b_disadvantaged, bool, True),
        ("type_b_detainee", e.type_b_detainee, bool, True),
        ("service_lodging", e.service_lodging, ServiceLodging, True),
        ("impatriati", e.impatriati, ImpatriatiRegime, True),
    )
