"""The small hotels keep every rule of the main Turismo file but the pay table.

Art. 152 c. 2 of the renewal of 5 July 2024 (PDF p. 43) sets a lower paga
base for the hotels of one and two stars and the campsites of up to 1,200
presenze-licenza; no other clause of the text sets them apart.  Each block
of the two files is the same but for its sources and descriptions, and the
engine reads no CCNL id: a rule tested on the main file holds here.

Level 4 of the small hotels: 1,653.98 to April 2026, 1,688.98 from May.
"""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from importlib.resources import files
from typing import Any

import pytest

from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.inputs import Weekday, WeeklyHours
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)

pytestmark = pytest.mark.census("turismo-federalberghi-alberghi-minori")

_TEXT = {"provenance", "extraction", "description", "note", "quote", "transformation"}
#: The pay table before the renewal, lower like the one after it.
_TABLE = {"minimum_before", "minimum_before_source"}


def _rules(value: Any) -> Any:  # noqa: ANN401 - any JSON value
    """Return ``value`` without its sources, descriptions and pay table.

    Returns:
        The same JSON value, the keys of the sources and of the table left out.
    """
    if isinstance(value, dict):
        return {
            key: _rules(item)
            for key, item in value.items()
            if key not in _TEXT | _TABLE and not key.endswith("_provenance")
        }
    return [_rules(item) for item in value] if isinstance(value, list) else value


def _blocks(ccnl: str) -> dict[str, Any]:
    """Return the rules of a file by block, the pay table left out.

    Returns:
        One entry per key of ``parameters`` and ``work_rules``, one for the
        levels and one for each other block.
    """
    path = f"knowledge/agreement/{ccnl}.json"
    data = json.loads(
        files("italian_payroll_engine").joinpath(path).read_text(encoding="utf-8")
    )
    blocks = {
        f"{part}.{key}": _rules(value)
        for part in ("parameters", "work_rules")
        for key, value in data[part].items()
    }
    blocks["apprenticeship"] = _rules(data["apprenticeship"])
    blocks["entry_pay"] = _rules(data["entry_pay"])
    blocks["levels"] = [
        {key: _rules(value) for key, value in level.items() if key != "base_salary"}
        for level in data["levels"]
    ]
    return blocks


@pytest.mark.parametrize("block", sorted(_blocks(MAIN)))
def test_the_block_is_the_one_of_the_main_file(block: str) -> None:
    """A rule changed in one of the two files only fails here."""
    small = _blocks(SMALL)

    assert set(small) == set(_blocks(MAIN))
    assert small[block] == _blocks(MAIN)[block]


@pytest.mark.parametrize(
    ("kind", "month", "due"),
    [
        ("regular", 3, "1653.98"),
        ("regular", 6, "1688.98"),
        ("fourteenth", 6, "1688.98"),
        ("thirteenth", 12, "1688.98"),
    ],
    ids=["march", "june", "fourteenth", "thirteenth"],
)
def test_the_month_and_the_extra_months(kind: str, month: int, due: str) -> None:
    """Arts. 152 c. 2, 160 and 161: one month of the lower table."""
    assert run(kind, month, ccnl=SMALL).period_gross == Decimal(due)


def test_the_sunday_with_another_rest_day() -> None:
    """Art. 126: 8 x 1,653.98 / 172 x 10% = 7.69."""
    sunday = HolidayWorkEvent(
        date(2026, 3, 8), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
    )
    result = run(
        "regular", 3, ccnl=SMALL, events=(sunday,), weekly_rest_day=Weekday.MONDAY
    )

    assert amount(result, "_evt0") == Decimal("7.69")


def test_the_holiday_on_the_rest_day() -> None:
    """Art. 127 c. 4: 25 April 2026, a Saturday, 1,653.98 / 26 = 63.61."""
    result = run("regular", 4, ccnl=SMALL, weekly_rest_day=Weekday.SATURDAY)
    paid = [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday_")
    ]

    assert paid == [Decimal("63.61")]


def test_the_part_time_month() -> None:
    """Art. 69 c. 1: twenty hours of forty, 1,653.98 / 2 = 826.99."""
    hours = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }

    assert run("regular", 3, ccnl=SMALL, employment=hours).period_gross == Decimal(
        "826.99"
    )
