"""Integration tests: Employment fields wired through the pipeline."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_CCNL = "metalmeccanico-federmeccanica"
_EMPLOYER = EmployerProfile(headcount=Headcount(50))
_new_hire = SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP)


@pytest.fixture(scope="module")
def engine() -> PayrollEngine:
    """Shared engine instance for the module.

    Returns:
        A :class:`PayrollEngine` backed by the bundled knowledge data.
    """
    return PayrollEngine.bundled()


def _run(engine: PayrollEngine, **fields: Any) -> Decimal:  # noqa: ANN401
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 28),
            employment=Employment(
                ccnl_id=_CCNL, level_code="C3", contract_type=Permanent(), **fields
            ),
            employer=_EMPLOYER,
        )
    )
    return result.period_gross


def test_part_time_reduces_gross(engine: PayrollEngine) -> None:
    """Part-time fraction applied: half-time gross == half full-time gross."""
    full = _run(engine)
    half = _run(
        engine,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    assert half == full * Decimal("0.5")


def test_seniority_increases_gross(engine: PayrollEngine) -> None:
    """60 months seniority unlocks increments and raises period gross."""
    base = _run(engine, seniority=_new_hire)
    with_seniority = _run(
        engine, seniority=SeniorityFact(60, date(2026, 1, 1), SenioritySource.PAYSLIP)
    )
    assert with_seniority > base


def test_roles_forwarded(engine: PayrollEngine) -> None:
    """Passing roles does not crash; result is a positive amount."""
    gross = _run(engine, roles=frozenset({"caposquadra"}))
    assert gross > Decimal(0)


def test_employment_dates_select_the_year_runs(engine: PayrollEngine) -> None:
    """Employed 1 March to 31 May: three regular runs and no tredicesima."""
    year = engine.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="C3",
                employment_period=EmploymentPeriod(date(2026, 3, 1), date(2026, 5, 31)),
                contract_type=Permanent(),
            ),
            employer=_EMPLOYER,
        )
    )
    assert [r.run.run_id for r in year.period_results if r.run] == [
        "2026-03-regular",
        "2026-04-regular",
        "2026-05-regular",
    ]
