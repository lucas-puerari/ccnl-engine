"""Art. 44, signed 15 March 2024 tables, PDF pp. 4 and 6-7.

Each entry is the printed tabellare, not a result inferred from the engine.
For example, stone level 4: 1,744.38 + 41.56 = 1,785.94 in January
2026; 1,785.94 + 45.72 = 1,831.66 in October 2026.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_WOOD = {
    "AS": ("2230.81", "2278.43"),
    "A": ("2079.31", "2123.69"),
    "B": ("1900.65", "1941.22"),
    "CS": ("1818.04", "1856.85"),
    "C": ("1734.61", "1771.64"),
    "D": ("1639.71", "1674.71"),
    "E": ("1552.82", "1585.97"),
    "F": ("1458.99", "1490.13"),
}
_STONE = {
    "1": ("2332.56", "2392.27"),
    "2": ("2186.92", "2242.91"),
    "3": ("1904.41", "1953.16"),
    "4": ("1785.94", "1831.66"),
    "5": ("1718.71", "1762.71"),
    "6": ("1639.64", "1681.62"),
    "7": ("1524.36", "1563.38"),
}


def _printed(column: int, table: dict[str, tuple[str, str]]) -> dict[str, Decimal]:
    return {code: Decimal(row[column]) for code, row in table.items()}


def _actual(day: date, table: dict[str, tuple[str, str]]) -> dict[str, Decimal]:
    agreement = load_ccnl(_ID)
    return {
        code: agreement.level_by_code(code).base_salary.value_at(day) for code in table
    }


_WOOD_PMI = {
    "AS": ("2245.77", "2294.75"),
    "A": ("2093.28", "2138.93"),
    "B": ("1913.42", "1955.15"),
    "CS": ("1830.25", "1870.17"),
    "C": ("1746.23", "1784.31"),
    "D": ("1650.71", "1686.71"),
    "E": ("1563.23", "1597.32"),
    "F": ("1468.78", "1500.81"),
}
_STONE_PMI = {
    "1": ("2347.49", "2409.92"),
    "2": ("2200.91", "2259.44"),
    "3": ("1916.60", "1967.57"),
    "4": ("1797.37", "1845.17"),
    "5": ("1729.71", "1775.71"),
    "6": ("1650.13", "1694.01"),
    "7": ("1534.12", "1574.92"),
}


def test_stone_other_levels_2026() -> None:
    """The seven stone grades in the third and fourth tranches, pp. 6-7."""
    for index, day in enumerate((date(2026, 1, 1), date(2026, 10, 1))):
        assert _actual(day, _STONE) == _printed(index, _STONE)


def test_stone_pmi_2026() -> None:
    """The signed stone PMI tables pp. 11-12, not the artisan table."""
    agreement = load_ccnl(_ID)
    for index, day in enumerate((date(2026, 1, 1), date(2026, 10, 1))):
        assert {
            code: agreement
            .level_by_code(code)
            .base_salary_by_subsector["lapidei_pmi"]
            .value_at(day)
            for code in _STONE_PMI
        } == _printed(index, _STONE_PMI)
    result = commercio_run(
        ccnl_id=_ID,
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei_pmi"),
    )
    assert any(
        i.item_id.startswith("base_salary") and i.amount == Decimal("1729.71")
        for i in result.pay_items
    )


def test_stone_pmi_october_2026_payroll() -> None:
    """Art. 44, signed PMI stone table p. 12: 1,729.71 + 46 = 1,775.71."""
    result = commercio_run(
        month=10,
        ccnl_id=_ID,
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei_pmi"),
    )
    assert any(
        i.item_id.startswith("base_salary") and i.amount == Decimal("1775.71")
        for i in result.pay_items
    )


def test_wood_pmi_2026() -> None:
    """The signed wood PMI tables pp. 8-9, unlike artisan level D."""
    agreement = load_ccnl(_ID)
    for index, day in enumerate((date(2026, 1, 1), date(2026, 10, 1))):
        assert {
            code: agreement
            .level_by_code(code)
            .base_salary_by_subsector["legno_pmi"]
            .value_at(day)
            for code in _WOOD_PMI
        } == _printed(index, _WOOD_PMI)
    result = commercio_run(
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno_pmi"),
    )
    assert any(
        i.item_id.startswith("base_salary") and i.amount == Decimal("1650.71")
        for i in result.pay_items
    )


def test_wood_october_2026() -> None:
    """All eight wood grades at the October boundary, p. 4."""
    assert _actual(date(2026, 10, 1), _WOOD) == _printed(1, _WOOD)


def test_wood_artisan_october_2026_payroll() -> None:
    """Art. 44, signed artisan wood table p. 4: 1,639.71 + 35 = 1,674.71."""
    result = commercio_run(
        month=10,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
    )
    assert any(
        i.item_id.startswith("base_salary") and i.amount == Decimal("1674.71")
        for i in result.pay_items
    )


def test_wood_other_levels_2026() -> None:
    """All eight wood grades at the January boundary, p. 4."""
    assert _actual(date(2026, 1, 1), _WOOD) == _printed(0, _WOOD)


@pytest.mark.parametrize(
    ("sector", "level", "month", "tabellare"),
    [
        ("lapidei", "5", 1, "1718.71"),
        ("lapidei", "5", 10, "1762.71"),
        ("legno", "D", 1, "1639.71"),
    ],
    ids=["stone-third-tranche", "stone-fourth-tranche", "wood-third-tranche"],
)
def test_artisan_tables_of_2026_reach_the_payslip(
    sector: str, level: str, month: int, tabellare: str
) -> None:
    """Art. 44, signed tables pp. 4 and 6-7: the printed amount is the month.

    Stone 5: 1,678.71 + 40 = 1,718.71, then + 44 = 1,762.71.
    """
    result = commercio_run(
        month=month,
        ccnl_id=_ID,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
    )

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    ] == [Decimal(tabellare)]
