"""The worker's week and role hours in the agreement of a run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import NoPensionFund, WeeklyHours
from italian_payroll_engine.period.context.agreement.week.services import (
    with_role_hours,
    with_worker_week,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

_DAY = date(2026, 9, 1)


def _request(ccnl: str, level: str) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=9),
        payment_date=date(2026, 9, 27),
        ccnl_id=ccnl,
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(10)),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=9, year=2026),
    )


def test_flat_level_divides_by_actual_hours() -> None:
    """Night assistance: 48 hours times 52 / 12 is 208 monthly hours."""
    ccnl = load_ccnl("lavoro-domestico-non-convivente")
    request = replace(
        _request("lavoro-domestico-non-convivente", "BS_NOTTE"),
        weekly_hours=WeeklyHours(Decimal(48)),
    )
    result = with_worker_week(ccnl, request, None)
    assert result.parameters.hourly_divisor.value_at(_DAY) == Decimal(208)


def test_flat_level_sets_ceiling_without_actual_hours() -> None:
    """Night assistance has a ceiling of 48 hours even without a stated week."""
    ccnl = load_ccnl("lavoro-domestico-non-convivente")
    result = with_worker_week(
        ccnl, _request("lavoro-domestico-non-convivente", "BS_NOTTE"), None
    )
    assert result.parameters.flat_pay_max_weekly_hours == Decimal(48)


def test_request_category_selects_category_divisor() -> None:
    """Grafica impiegati divide by 170 rather than the general 173."""
    ccnl = load_ccnl("grafica-editoria-aieg")
    request = replace(
        _request("grafica-editoria-aieg", "D2"), category=WorkerCategory.IMPIEGATO
    )
    result = with_worker_week(ccnl, request, None)
    assert result.parameters.hourly_divisor.value_at(_DAY) == Decimal(170)


def test_week_category_selects_week_divisor() -> None:
    """Grafica impiegati on a 36-hour week divide by 156."""
    ccnl = load_ccnl("grafica-editoria-aieg")
    request = replace(
        _request("grafica-editoria-aieg", "D2"),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    result = with_worker_week(ccnl, request, WorkerCategory.IMPIEGATO)
    assert result.parameters.hourly_divisor.value_at(_DAY) == Decimal(156)


def test_level_week_selects_divisor_when_week_not_stated() -> None:
    """Sanità D4 has 38 hours: 26 daily units times 6.33 gives 164.58."""
    ccnl = load_ccnl("sanita-privata-aiop-aris")
    result = with_worker_week(ccnl, _request("sanita-privata-aiop-aris", "D4"), None)
    assert result.parameters.hourly_divisor.value_at(_DAY) == Decimal("164.58")


def test_role_week_scales_divisor() -> None:
    """Chimica discontinuous role: 175 times 48 / 37.5 gives 224."""
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica")
    request = replace(
        _request("chimica-affini-pmi-unionchimica", "B"),
        full_time_weekly_hours=WeeklyHours(Decimal(48)),
        roles=frozenset({"discontinuo"}),
    )
    result = with_role_hours(ccnl, request, None)
    assert result.parameters.hourly_divisor.value_at(_DAY) == Decimal(224)


def test_tannery_role_week_moves_overtime_threshold() -> None:
    """In concia the role's 48-hour band starts at 45 for a 45-hour week."""
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica")
    request = replace(
        _request("chimica-affini-pmi-unionchimica", "B"),
        full_time_weekly_hours=WeeklyHours(Decimal(45)),
        roles=frozenset({"discontinuo"}),
        employer=EmployerProfile(headcount=Headcount(10), subsector="concia"),
    )
    result = with_role_hours(ccnl, request, None)
    assert result.work_rules is not None
    supplements = result.work_rules.time_supplements
    assert supplements is not None
    band = next(b for b in supplements.overtime_bands if b.code == "OT_DISCONTINUI_48")
    assert band.hour_threshold_per_week == Decimal(45)
