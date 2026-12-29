"""Turismo Confesercenti: the tables of the agencies and of the small firms.

CNEL 246905, text dated 22 July 2024.  Travel agencies, art. 159, PDF p. 116:
level 4 "1.600,69 1.640,69 1.680,69 1.710,69 1.750,69" from July 2024, September
2025, September 2026, June 2027 and December 2027.  Small agencies, art. 403,
pp. 261-262: "1.587,01 1.627,01 1667,01 1697,01 1737,01" on the same dates, with
no row for the quadri.  Small hotels, art. 229, p. 164, and campsites of up to
1,200 presences, art. 275, pp. 187-188: 6.71 less than the hotels at level 4,
table at p. 421.

September 2026, level 4, ten hours of overtime at 30% over 172: agency 1,680.69
-> 127.03, small agency 1,667.01 -> 125.99, small hotel 1,688.98 -> 127.66.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("turismo-confesercenti")

_LEVELS = {level.code: level for level in load_ccnl("turismo-confesercenti").levels}
#: What art. 229 c. 1 and art. 275 c. 1 take off the table of the hotels.
_HOTEL_REDUCTIONS = {
    "QA": "11.36",
    "QB": "10.33",
    "1": "10.33",
    "2": "8.78",
    "3": "7.75",
    "4": "6.71",
    "5": "6.20",
    "6S": "5.68",
    "6": "5.68",
    "7": "5.16",
}


@pytest.mark.parametrize(
    ("subsector", "month", "base"),
    [
        ("agenzie_viaggio", 8, "1640.69"),
        ("agenzie_viaggio", 9, "1680.69"),
        ("agenzie_viaggio_minori", 8, "1627.01"),
        ("agenzie_viaggio_minori", 9, "1667.01"),
        ("alberghi_minori", 4, "1653.98"),
        ("alberghi_minori", 5, "1688.98"),
        (None, 9, "1695.69"),
    ],
    ids=[
        "agency-august",
        "agency-september",
        "small-agency-august",
        "small-agency-september",
        "small-hotel-april",
        "small-hotel-may",
        "hotel",
    ],
)
def test_each_firm_pays_its_table(subsector: str | None, month: int, base: str) -> None:
    """The pay of level 4 before and after the increase of 2026."""
    result = run(
        "regular",
        month,
        ccnl="turismo-confesercenti",
        employer={"subsector": subsector},
    )
    (item,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    assert item.amount == Decimal(base)


@pytest.mark.parametrize("code", _HOTEL_REDUCTIONS)
def test_the_small_hotels_have_the_reduction_of_the_article(code: str) -> None:
    """Every date of the printed table is the one of the hotels less the article."""
    level = _LEVELS[code]
    small = [p.value for p in level.base_salary_by_subsector["alberghi_minori"].periods]
    assert len(small) == 5
    assert small == [
        value - Decimal(_HOTEL_REDUCTIONS[code])
        for p in level.base_salary.periods
        if (value := p.value) is not None
    ]


def test_the_quadri_of_a_small_agency_have_the_table_of_the_agencies() -> None:
    """The table of the small agencies starts at level 1."""
    for code in ("QA", "QB"):
        tables = _LEVELS[code].base_salary_by_subsector
        values = [
            [p.value for p in tables[name].periods]
            for name in ("agenzie_viaggio", "agenzie_viaggio_minori")
        ]
        assert values[0] == values[1]


def test_the_agencies_reach_the_hotels_in_december_2027() -> None:
    """From December 2027 the two tables have the same amounts at every level."""
    last = date(2027, 12, 1)
    for level in _LEVELS.values():
        agency = level.base_salary_by_subsector["agenzie_viaggio"]
        assert agency.value_at(last) == level.base_salary.value_at(last)
        assert agency.value_at(date(2027, 11, 1)) != level.base_salary.value_at(last)


@pytest.mark.parametrize(
    ("subsector", "day", "night"),
    [
        ("agenzie_viaggio", "127.03", "146.57"),
        ("agenzie_viaggio_minori", "125.99", "145.38"),
        ("alberghi_minori", "127.66", "157.11"),
    ],
    ids=["agency", "small-agency", "small-hotel"],
)
def test_the_overtime_follows_the_section(subsector: str, day: str, night: str) -> None:
    """The small agencies have 50% at night like the agencies, the hotels 60%."""
    paid = [
        amount(
            run(
                "regular",
                9,
                ccnl="turismo-confesercenti",
                events=(OvertimeEvent(date(2026, 9, 15), Decimal(10), kind=kind),),
                employer={"subsector": subsector},
            ),
            "_evt0",
        )
        for kind in (OvertimeKind.WEEKDAY, OvertimeKind.NIGHT)
    ]
    assert paid == [Decimal(day), Decimal(night)]
