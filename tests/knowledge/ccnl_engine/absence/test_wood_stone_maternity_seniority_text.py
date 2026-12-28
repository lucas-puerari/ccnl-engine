"""2024 renewal art. 51 p. 4 counts maternity leave as contractual service."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import MaternityLeaveEvent
from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.turismo_cases import run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_maternity_month_counts_for_the_biennial_step() -> None:
    """Two years since hire includes the March maternity month: level D EUR 14.296."""
    result = run(
        "regular",
        3,
        ccnl="legno-lapidei-artigianato-confartigianato",
        hired=date(2024, 3, 1),
        events=(MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31)),),
        employment={"level_code": "D", "category": WorkerCategory.IMPIEGATO},
    )
    assert any(
        item.amount == Decimal("14.30") and "seniority" in item.item_id
        for item in result.pay_items
    )
