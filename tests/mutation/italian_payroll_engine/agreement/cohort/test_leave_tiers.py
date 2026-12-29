"""A hire cohort's extra ferie cannot be reduced by a role's ordinary tier."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.cohort.rules import (
    _annual_leave_days,
    with_cohorts,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.models import LeaveEntitlementTier
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource


@pytest.mark.parametrize(
    ("hire_day", "role", "expected"),
    [
        (date(1996, 3, 30), "gruppi_1_2", "27.5"),
        (date(1996, 3, 31), "gruppi_1_2", "25"),
        (date(1996, 3, 30), "gruppo_3", "25"),
    ],
)
def test_legacy_entitlement_overrides_lower_role_tier(
    hire_day: date, role: str, expected: str
) -> None:
    """The signed pre-31 March 1996 group 1/2 right survives a 25-day tier."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="C",
        period_id=PeriodId(year=2026, month=1),
        payment_date=date(2026, 1, 27),
        employment_period=EmploymentPeriod(hire_day, None),
        seniority=SeniorityFact.since(hire_day, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset({role}),
    )
    actual = with_cohorts(ccnl, request, request.period_id)
    assert actual.work_rules is not None
    assert actual.work_rules.leave_rules is not None
    assert actual.work_rules.leave_rules.annual_days(
        360, date(2026, 1, 31), frozenset({role})
    ) == Decimal(expected)


def test_cohort_preserves_role_entitlement_greater_than_legacy() -> None:
    """A hypothetical 30-day role remains above the 27.5-day cohort."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    assert ccnl.work_rules is not None
    leave = ccnl.work_rules.leave_rules
    assert leave is not None
    enhanced = leave.model_copy(
        update={
            "entitlement_tiers": (
                *leave.entitlement_tiers,
                LeaveEntitlementTier(
                    service_months_min=121, annual_days=Decimal(30), role="greater"
                ),
            )
        }
    )
    work = ccnl.work_rules.model_copy(update={"leave_rules": enhanced})
    ccnl = ccnl.model_copy(update={"work_rules": work})
    hire_day = date(1996, 3, 30)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="C",
        period_id=PeriodId(year=2026, month=1),
        payment_date=date(2026, 1, 27),
        employment_period=EmploymentPeriod(hire_day, None),
        seniority=SeniorityFact.since(hire_day, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset({"gruppi_1_2", "greater"}),
    )
    actual = with_cohorts(ccnl, request, request.period_id)
    assert actual.work_rules is not None
    assert actual.work_rules.leave_rules is not None
    assert actual.work_rules.leave_rules.annual_days(
        360, date(2026, 1, 31), request.roles
    ) == Decimal(30)


@pytest.mark.parametrize(
    ("week_days", "expected"), [(None, "27.5"), (5, "27.5"), (6, "33")]
)
def test_the_days_of_the_cohort_follow_the_working_week(
    week_days: int | None, expected: str
) -> None:
    """27.5 days on five days a week are 27.5 / 5 x 6 = 33 on six."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    hire_day = date(1996, 3, 30)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="C",
        period_id=PeriodId(year=2026, month=1),
        payment_date=date(2026, 1, 27),
        employment_period=EmploymentPeriod(hire_day, None),
        seniority=SeniorityFact.since(hire_day, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset({"gruppi_1_2"}),
        full_time_week_days=week_days,
    )
    assert ccnl.work_rules is not None
    (cohort,) = (c for c in ccnl.work_rules.hire_cohorts if c.annual_leave_days_by_week)
    assert _annual_leave_days(cohort, request) == Decimal(expected)
