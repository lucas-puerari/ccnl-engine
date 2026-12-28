"""SMI signed 2022 arts. 91, 93, 98, 100, 107, 109, PDF pp. 95-107.

At level 3 the December 2026 minimum is EUR 1853.17 (renewal p. 37).
One twelfth is EUR 154.4308; a full year pays EUR 1853.17. A
Sunday holiday adds 1853.17 / 26 = EUR 71.28 in November 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("category", "hired"),
    [
        pytest.param(WorkerCategory.OPERAIO, date(2026, 1, 1), id="operaio"),
        pytest.param(WorkerCategory.IMPIEGATO, date(2026, 1, 1), id="impiegato"),
    ],
)
def test_christmas_is_one_month_of_pay(
    category: WorkerCategory, hired: date
) -> None:
    """Arts. 93 and 109 pay a full month at Christmas for a full year."""
    result = run(
        12, ccnl="tessile-smi", level="3", category=category, hired=hired,
        thirteenth=True, roles=frozenset(), funds=frozenset(),
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.startswith("base_salary")
    ] == [Decimal("1853.17")]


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
        11, ccnl="tessile-smi", level="3", category=category,
        hired=date(2026, 1, 1), roles=frozenset(), funds=frozenset(),
    )
    assert [
        item.amount for item in result.pay_items
        if item.item_id.startswith("sunday_holiday_")
    ] == [
        Decimal("71.28")
    ]
