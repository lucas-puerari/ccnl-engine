"""Multiservizi cooperative art. 24: the allowance for difficult work.

CCNL of 8 June 2021: 15% of the daily tabellare for each day of the work, the
day being the month over 22 on a week of five days (art. 19).  Level 2 since
May 2026: tabellare 854.21, so one day is 854.21 / 22 x 15% = 5.82.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.multiservizi_cases import COOP, OPERAIO
from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("multiservizi-cooperative-confapi")
@pytest.mark.parametrize(
    ("roles", "paid"),
    [(frozenset({"lavoro_disagiato"}), ["5.82"]), (frozenset[str](), [])],
    ids=["difficult-work", "ordinary-work"],
)
def test_one_day_of_difficult_work(roles: frozenset[str], paid: list[str]) -> None:
    """The stated role and day, and nothing without the role."""
    result = run(
        "regular",
        5,
        ccnl=COOP,
        employment={
            "level_code": "2",
            "category": OPERAIO,
            "roles": roles,
            "full_time_week_days": 5,
        },
        facts={"presence_days": 1},
    )

    assert [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == "HARDSHIP"
    ] == [Decimal(a) for a in paid]
