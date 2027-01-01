"""Published Federchimica comparto TEM tables, selected through the public API."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.catalog.services import list_levels
from italian_payroll_engine.limitation.scope.models import LimitationFacts
from italian_payroll_engine.period.services import bundled_repository

_ID = "chimica-farmaceutica-federchimica"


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
