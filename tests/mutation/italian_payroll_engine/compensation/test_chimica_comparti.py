"""Published Federchimica comparto TEM tables, selected through the public API."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.catalog.services import list_levels
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.limitation.scope.models import LimitationFacts
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import bundled_repository

_ID = "chimica-farmaceutica-federchimica"
_ENGINE = PayrollEngine.bundled()


def _run(level: str, subsector: str | None, year: int, month: int) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                employment_period=EmploymentPeriod(date(2024, 7, 1), None),
                pension_fund=NoPensionFund(),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(50),
                subsector=subsector,
                second_level_premium=True,
            ),
        )
    )


@pytest.mark.parametrize(
    ("level", "sector", "year", "month", "expected"),
    [
        ("D1", "fibre", 2026, 1, "2300.26"),
        ("D1", "fibre", 2026, 7, "2356.26"),
        ("C3", "abrasivi", 2026, 1, "2164.97"),
        ("Q1", "lubrificanti", 2026, 1, "3559.00"),
        ("Q1", "lubrificanti", 2026, 7, "3652.00"),
    ],
)
def test_comparto_monthly_tem(
    level: str, sector: str, year: int, month: int, expected: str
) -> None:
    """The selected sector's monthly base earning matches the published table."""
    result = _run(level, sector, year, month)
    (base,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    assert base.amount == Decimal(expected)


@pytest.mark.parametrize(
    ("level", "sector", "day", "expected"),
    [
        ("D1", "fibre", date(2025, 1, 1), "2185.26"),
        *[("D1", "fibre", date(2025, m, 1), "2281.26") for m in (8, 9, 10, 11)],
        ("Q1", "lubrificanti", date(2025, 8, 1), "3528.00"),
    ],
)
def test_2025_salary_series_without_bundled_2025_tax(
    level: str, sector: str, day: date, expected: str
) -> None:
    """The bundle has no 2025 tax tables, so 2025 payroll cannot run."""
    ccnl = load_ccnl(_ID)
    lv = ccnl.level_by_code(level)
    series = lv.base_salary_by_subsector.get(sector, lv.base_salary)
    assert next(
        p.value
        for p in series.periods
        if p.valid_from <= day and (p.valid_until is None or day < p.valid_until)
    ) == Decimal(expected)


def test_sector_only_level_and_missing_positions() -> None:
    """A sector-only level needs its sector; absent levels cannot be selected."""
    with pytest.raises(InvalidInputError, match="exists only"):
        _run("C3", None, 2026, 1)
    with pytest.raises(InvalidInputError, match="not in the table"):
        _run("A2", "abrasivi", 2026, 1)
    with pytest.raises(InvalidInputError, match="not in the table"):
        _run("D1", "lubrificanti", 2026, 1)


def test_fourteenth_month_limitation_is_sector_scoped() -> None:
    """Only a Lubrificanti/GPL fourteenth-month run matches the blocking gap."""
    ccnl = load_ccnl(_ID)
    (gap,) = (
        limit
        for limit in ccnl.limitations
        if limit.variant == "lubrificanti_fourteenth_month"
    )
    facts = LimitationFacts(
        ccnl_id=_ID,
        as_of=date(2026, 7, 1),
        contract_type="permanent",
        level_code="Q1",
        worker_category=None,
        seniority_months=None,
        applicable=frozenset({"base_salary"}),
        subsector="lubrificanti",
        run_kind="fourteenth",
    )
    assert gap.applies_to(facts)
    assert not gap.applies_to(replace(facts, run_kind="regular"))
    assert not gap.applies_to(replace(facts, subsector=None))


def test_list_sector_classifications() -> None:
    """The catalog lists the positions of the requested sector only."""
    repo = bundled_repository()
    ordinary = {level.code for level in list_levels(repo, _ID)}
    abrasivi = {level.code for level in list_levels(repo, _ID, subsector="abrasivi")}
    lubrificanti = {
        level.code for level in list_levels(repo, _ID, subsector="lubrificanti")
    }
    assert "C3" not in ordinary
    assert abrasivi == {
        "A1",
        "B1",
        "B2",
        "C1",
        "C2",
        "C3",
        "D1",
        "D2",
        "D3",
        "E1",
        "E2",
        "E3",
        "F",
    }
    assert lubrificanti == {"Q1", "Q2", "A", "B", "C", "D", "E", "F", "G", "H", "I"}
