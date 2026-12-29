"""Signed 2025 renewal pp. 19, 26, 30-31 and its minimum table."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_elastic_increase_pays_sixteen_per_cent() -> None:
    """Four hours at I: (1614.73 + 30) / 173 * 4 * 1.16 = 44.11."""
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        events=(
            OvertimeEvent(
                date(2026, 1, 8), Decimal(4), kind=OvertimeKind("elastica_aumento")
            ),
        ),
    )
    assert amount(result, "_evt0") == Decimal("44.11")


@pytest.mark.parametrize(
    ("level", "april", "december"),
    [
        ("I", "1710.59", "1722.57"),
        ("H", "1902.75", "1916.08"),
        ("G", "1995.27", "2009.25"),
        ("F", "2141.12", "2156.12"),
        ("E", "2198.03", "2213.43"),
        ("D", "2290.44", "2306.49"),
        ("C", "2319.60", "2335.85"),
        ("B", "2350.48", "2366.95"),
        ("A", "2491.49", "2508.94"),
        ("Q", "2646.13", "2664.67"),
    ],
)
def test_2028_minimum_columns(level: str, april: str, december: str) -> None:
    """The two 2028 columns are minimum pay, not separate allowances."""
    agreement = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    selected = next(item for item in agreement.levels if item.code == level)
    assert selected.base_salary.value_at(date(2028, 4, 1)) == Decimal(april)
    assert selected.base_salary.value_at(date(2028, 12, 1)) == Decimal(december)


def test_employer_stated_classification_changes_pay() -> None:
    """A stated H position instead of I changes the January 2027 minimum by 181.38."""
    agreement = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    amounts = {
        level.code: level.base_salary.value_at(date(2027, 1, 1))
        for level in agreement.levels
        if level.code in {"I", "H"}
    }
    assert amounts["I"] == Decimal("1614.73")
    assert amounts["H"] == Decimal("1796.11")
    assert amounts["H"] - amounts["I"] == Decimal("181.38")
    june = {
        level.code: level.base_salary.value_at(date(2028, 6, 1))
        for level in agreement.levels
        if level.code in {"I", "H"}
    }
    assert june["I"] == Decimal("1710.59")
    assert june["H"] == Decimal("1902.75")
    assert june["H"] - june["I"] == Decimal("192.16")
    pay = {}
    for code in ("I", "H"):
        result = run(
            "regular",
            1,
            ccnl="gomma-plastica-federazione-gomma-plastica",
            employment={"level_code": code},
        )
        (base,) = (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("base_salary_")
        )
        pay[code] = base
    assert pay == {"I": Decimal("1614.73"), "H": Decimal("1796.11")}
