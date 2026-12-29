"""SMI signed 2022 arts. 91, 93, 98, 100, 107, 109, PDF pp. 95-107.

At level 3 the December 2026 minimum is EUR 1853.17 (renewal p. 37).
One twelfth is EUR 154.4308; a full year pays EUR 1853.17. A
Sunday holiday adds 1853.17 / 26 = EUR 71.28 in November 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("category", "hired"),
    [
        pytest.param(WorkerCategory.OPERAIO, date(2026, 1, 1), id="operaio"),
        pytest.param(WorkerCategory.IMPIEGATO, date(2026, 1, 1), id="impiegato"),
    ],
)
def test_christmas_is_one_month_of_pay(category: WorkerCategory, hired: date) -> None:
    """Arts. 93 and 109 pay a full month at Christmas for a full year."""
    result = run(
        12,
        ccnl="tessile-smi",
        level="3",
        category=category,
        hired=hired,
        thirteenth=True,
        roles=frozenset(),
        funds=frozenset(),
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("base_salary")
    ] == [Decimal("1853.17")]


def test_intermedio_christmas_month() -> None:
    """Art. 100 p. 102: an intermedio gets one month's pay at Christmas.

    The engine's legal category vocabulary has no intermedio: this role uses
    impiegato for the shared thirteenth calculation. Category-specific bases
    and absences are not asserted by this test.
    """
    result = run(
        12,
        ccnl="tessile-smi",
        level="3",
        category=WorkerCategory.IMPIEGATO,
        hired=date(2026, 1, 1),
        thirteenth=True,
        roles=frozenset({"intermedio"}),
        funds=frozenset(),
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("base_salary")
    ] == [Decimal("1853.17")]


def test_intermedio_gets_the_sunday_overlap_as_well() -> None:
    """Art. 98 p. 100: 1 November 2026 on Sunday adds 1853.17 / 26 = 71.28."""
    result = run(
        11,
        ccnl="tessile-smi",
        level="3",
        category=WorkerCategory.IMPIEGATO,
        hired=date(2026, 1, 1),
        roles=frozenset({"intermedio"}),
        funds=frozenset(),
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("sunday_holiday_")
    ] == [Decimal("71.28")]


@pytest.mark.parametrize(
    "category",
    [
        pytest.param(WorkerCategory.OPERAIO, id="operaio"),
        pytest.param(WorkerCategory.IMPIEGATO, id="impiegato"),
    ],
)
def test_all_saints_on_sunday_adds_a_twenty_sixth(
    category: WorkerCategory,
) -> None:
    """Arts. 91 and 107: 1 November 2026 is Sunday; 4 November is excluded."""
    result = run(
        11,
        ccnl="tessile-smi",
        level="3",
        category=category,
        hired=date(2026, 1, 1),
        roles=frozenset(),
        funds=frozenset(),
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("sunday_holiday_")
    ] == [Decimal("71.28")]
