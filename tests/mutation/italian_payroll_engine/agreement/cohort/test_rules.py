"""Hire-cohort selection and its effect on contractual rules."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.cohort.rules import (
    _holds,
    _own_track,
    _unpaid,
    cohort_issue,
    cohort_of,
    with_cohorts,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.models import LeaveEntitlementTier
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

_PERIOD = PeriodId(2026, 3)
_DAY = date(1999, 1, 1)


def _request() -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(
            headcount=Headcount(20), subsector="agenzie_scommesse"
        ),
        ccnl_id="commercio-confcommercio",
        level_code="5",
        period_id=_PERIOD,
        payment_date=date(2026, 3, 27),
        employment_period=EmploymentPeriod(_DAY, None),
        roles=frozenset({"ferie_trenta_giorni"}),
    )


def test_cohort_leave_sets_default_and_initial_tier() -> None:
    """The betting cohort keeps 30 days from the start of service."""
    ccnl = load_ccnl("commercio-confcommercio")
    work = with_cohorts(ccnl, _request(), _PERIOD).work_rules
    assert work is not None
    assert work.leave_rules is not None
    assert work.leave_rules.default_annual_days == Decimal(30)
    assert work.leave_rules.entitlement_tiers[0].service_months_min == 0
    assert work.leave_rules.entitlement_tiers[0].annual_days == Decimal(30)


def test_initial_tier_serializes_service_threshold_when_unset_fields_excluded() -> None:
    """The selected cohort explicitly records that its tier starts at month zero."""
    ccnl = load_ccnl("commercio-confcommercio")
    work = with_cohorts(ccnl, _request(), _PERIOD).work_rules
    assert work is not None
    assert work.leave_rules is not None
    tier = work.leave_rules.entitlement_tiers[0]
    assert tier.model_dump(exclude_unset=True) == {
        "service_months_min": 0,
        "annual_days": Decimal(30),
    }


def test_equal_role_tier_is_not_retained() -> None:
    """A role tier equal to the cohort's 30 days is redundant."""
    ccnl = load_ccnl("commercio-confcommercio")
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None
    tier = LeaveEntitlementTier(annual_days=Decimal(30), role="extra")
    leave = work.leave_rules.model_copy(update={"entitlement_tiers": (tier,)})
    ccnl = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"leave_rules": leave})}
    )
    result = with_cohorts(ccnl, _request(), _PERIOD).work_rules
    assert result is not None
    assert result.leave_rules is not None
    assert len(result.leave_rules.entitlement_tiers) == 1
    assert result.leave_rules.entitlement_tiers[0].role is None


def test_equal_default_does_not_replace_tiers() -> None:
    """An equal cohort entitlement does not replace existing service tiers."""
    ccnl = load_ccnl("commercio-confcommercio")
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None
    tier = LeaveEntitlementTier(service_months_min=12, annual_days=Decimal(31))
    leave = work.leave_rules.model_copy(
        update={"default_annual_days": Decimal(30), "entitlement_tiers": (tier,)}
    )
    ccnl = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"leave_rules": leave})}
    )
    result = with_cohorts(ccnl, _request(), _PERIOD).work_rules
    assert result is not None
    assert result.leave_rules is not None
    assert result.leave_rules.entitlement_tiers == (tier,)


def test_sickness_rules_are_replaced() -> None:
    """The betting cohort retains its sickness rules."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0]
    result = with_cohorts(ccnl, _request(), _PERIOD).work_rules
    assert result is not None
    assert result.sickness_rules == cohort.sickness_rules
    assert result.sickness_rules != ccnl.work_rules.sickness_rules


@pytest.mark.parametrize(
    ("level", "category", "expected"),
    [
        ("5", WorkerCategory.QUADRO, True),
        ("5", WorkerCategory.OPERAIO, False),
        ("5", None, False),
        ("missing", None, False),
    ],
)
def test_category_selection(
    level: str, category: WorkerCategory | None, *, expected: bool
) -> None:
    """The stated category wins over the category of the matching level."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0].model_copy(
        update={"categories": (WorkerCategory.QUADRO,)}
    )
    request = replace(_request(), level_code=level, category=category)
    assert _holds(cohort, ccnl, request, _DAY) is expected


def test_level_category_is_used_when_not_stated() -> None:
    """The level's category qualifies when no explicit category is supplied."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    level = next(level for level in ccnl.levels if level.code == "5")
    level = level.model_copy(update={"category": WorkerCategory.IMPIEGATO})
    ccnl = ccnl.model_copy(update={"levels": (level,)})
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0].model_copy(
        update={"categories": (WorkerCategory.IMPIEGATO,)}
    )
    assert _holds(cohort, ccnl, _request(), _DAY) is True


def test_subsector_places_worker() -> None:
    """The betting subsector is required for its cohort."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0]
    assert _holds(cohort, ccnl, _request(), _DAY) is True


def test_province_places_worker() -> None:
    """Trieste is within the Trieste cohort."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[1]
    assert (
        _holds(
            cohort, ccnl, replace(_request(), work_province="IT-TS"), date(1960, 1, 1)
        )
        is True
    )


def test_legacy_section_places_worker() -> None:
    """The legacy warehouse section qualifies for its cohort."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0]
    employer = EmployerProfile(headcount=Headcount(20), legacy_section_applicable=True)
    request = replace(_request(), employer=employer, category=WorkerCategory.IMPIEGATO)
    assert _holds(cohort, ccnl, request, date(1970, 1, 1)) is True


def test_seniority_start_selects_cohort_without_employment_period() -> None:
    """The start of recognised service substitutes for an unstated hire date."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    seniority = SeniorityFact.since(_DAY, SenioritySource.EMPLOYER_RECORDS)
    request = replace(_request(), employment_period=None, seniority=seniority)
    assert cohort_of(ccnl, request) == ccnl.work_rules.hire_cohorts[0]


def test_salary_cohort_uses_seniority_without_employment_period() -> None:
    """The pre-July 2000 salary table follows recognised service start."""
    ccnl = load_ccnl("consorzi-di-bonifica-snebi")
    level = next(level for level in ccnl.levels if level.base_salary_by_cohort)
    expected = level.base_salary_by_cohort[0].base_salary
    request = replace(
        _request(),
        ccnl_id="consorzi-di-bonifica-snebi",
        level_code=level.code,
        employment_period=None,
        seniority=SeniorityFact.since(_DAY, SenioritySource.EMPLOYER_RECORDS),
    )
    result = with_cohorts(ccnl, request, _PERIOD)
    selected = next(item for item in result.levels if item.code == level.code)
    assert selected.base_salary == expected


def test_apprentice_track_is_selected() -> None:
    """An A2 professionalising apprentice keeps the pre-2026 track."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0]
    request = replace(
        _request(),
        level_code="A2",
        contract_type=Apprentice(2),
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )
    assert _own_track(cohort, request) is True
    assert with_cohorts(ccnl, request, _PERIOD).apprenticeship == cohort.apprenticeship


def test_other_level_does_not_select_apprentice_track() -> None:
    """A professionalising apprentice to B1 does not take the A2 track."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0]
    request = replace(_request(), level_code="B1", contract_type=Apprentice(2))
    assert _own_track(cohort, request) is False


@pytest.mark.parametrize(
    ("sickness", "increments", "days", "leave_kind", "expected"),
    [
        (False, False, True, "normal", False),
        (False, False, True, "no_accrual", True),
        (False, False, True, "none", True),
        (False, False, False, "normal", True),
        (True, False, False, "normal", False),
        (False, True, False, "normal", False),
    ],
)
def test_unpaid_depends_on_actual_cohort_benefits(
    *, sickness: bool, increments: bool, days: bool, leave_kind: str, expected: bool
) -> None:
    """Only a cohort with no payable rule can be ignored."""
    ccnl = load_ccnl("commercio-confcommercio")
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None
    original = work.hire_cohorts[0]
    cohort = original.model_copy(
        update={
            "sickness_rules": original.sickness_rules if sickness else None,
            "seniority_increments": original.seniority_increments
            if increments
            else None,
            "annual_leave_days": Decimal(30) if days else None,
        }
    )
    leave = work.leave_rules
    if leave_kind == "no_accrual":
        leave = leave.model_copy(update={"ferie_accrual": None})
    work = work.model_copy(
        update={"leave_rules": None if leave_kind == "none" else leave}
    )
    assert _unpaid(cohort, work, _request()) is expected


def test_issue_reports_missing_hire_date() -> None:
    """A payable cohort with an unknown hire date requires seniority."""
    request = replace(_request(), employment_period=None, seniority=None)
    ctx = build_context(request, bundled_repository(), bundled_policies())
    issue = cohort_issue(ctx)
    assert issue is not None
    assert issue.fact == "seniority"


def test_issue_reports_missing_province_when_hire_date_is_known() -> None:
    """Known early hire and unknown province require the province, not hire date."""
    request = replace(
        _request(),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(date(1960, 1, 1), None),
        work_province=None,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    issue = cohort_issue(ctx)
    assert issue is not None
    assert issue.fact == "work_province"


def test_issue_uses_seniority_start_when_hire_date_unstated() -> None:
    """Known seniority can establish an early hire and expose a missing province."""
    request = replace(
        _request(),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=None,
        seniority=SeniorityFact.since(
            date(1960, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        work_province=None,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    issue = cohort_issue(ctx)
    assert issue is not None
    assert issue.fact == "work_province"


def test_issue_without_work_rules_is_absent() -> None:
    """Without work rules there is no cohort issue."""
    ctx = build_context(_request(), bundled_repository(), bundled_policies())
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": None})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    assert cohort_issue(ctx) is None


def test_apprenticeship_cohort_is_paid_for_covered_apprentice() -> None:
    """A matching apprenticeship track can affect pay."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0]
    request = replace(_request(), level_code="A2", contract_type=Apprentice(2))
    assert _unpaid(cohort, ccnl.work_rules, request) is False
