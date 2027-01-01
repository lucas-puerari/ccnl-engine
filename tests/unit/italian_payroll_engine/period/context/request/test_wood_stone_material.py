"""An omitted material is derived only for levels that identify it."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import Permanent, WeeklyHours, WorkerCategory
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.termination.notice.services import notice_terms

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ID = "legno-lapidei-artigianato-confartigianato"


def _context(level: str, subsector: str | None) -> RunContext:
    """Build the same period through the public context entry point.

    Returns:
        The normalised context of the requested material and level.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        period_id=PeriodId(2026, 1),
        payment_date=date(2026, 1, 28),
        ccnl_id=_ID,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        opening_state=PeriodState.zero(),
        roles=frozenset(),
        contract_type=Permanent(),
        weekly_hours=WeeklyHours(Decimal(40)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        employment_period=EmploymentPeriod(date(2023, 1, 1)),
    )
    context = build_context(request, bundled_repository(), bundled_policies())
    assert request.employer.subsector == subsector  # Caller input is not mutated.
    return context


def test_context_supplies_stone_rules_before_any_reader() -> None:
    """The request and selected rule set both carry the inferred stone material."""
    implicit = _context("5", None)
    explicit = _context("5", "lapidei")
    assert implicit.defaulted_subsector
    assert implicit.request.employer.subsector == "lapidei"
    assert implicit.contract.ccnl.work_rules == explicit.contract.ccnl.work_rules
    assert implicit.month_chains == explicit.month_chains
    assert not explicit.defaulted_subsector


def test_context_preserves_stone_small_firm_rules_and_pay() -> None:
    """The small-firm context takes stone rules but its own salary table."""
    craft = _context("5", "lapidei")
    small = _context("5", "lapidei_pmi")
    assert small.request.employer.subsector == "lapidei_pmi"
    assert not small.defaulted_subsector
    assert small.contract.ccnl.work_rules == craft.contract.ccnl.work_rules
    salary_difference = small.month_chains.month.base - craft.month_chains.month.base
    assert salary_difference == Decimal(11)


def test_inferred_material_reaches_notice_reader() -> None:
    """The notice entry point sees the same stone rules as an explicit firm."""
    implicit = _context("5", None)
    explicit = _context("5", "lapidei")
    assert notice_terms(implicit).rules == notice_terms(explicit).rules
    assert implicit.request.employer.subsector == "lapidei"
