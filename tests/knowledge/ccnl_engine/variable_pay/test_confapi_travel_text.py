"""Unionmeccanica-Confapi 3 July 2017, art. 7 (pp. 41-43): the trasferta.

Verbale of 17 June 2026: 51.28 a whole day, 13.14 a meal, 25.95 a night.  The
hour of level 5 with one scatto is 2,285.84 / 173 = 13.213.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from ccnl_engine.events import TravelAllowanceEvent
from tests.knowledge.ccnl_engine.confapi_cases import run
from tests.knowledge.ccnl_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_REPLACED = "travel_allowance_replaced"


def _away(days: int = 1, **facts: Any) -> TravelAllowanceEvent:  # noqa: ANN401
    stated: dict[str, Any] = {
        "meals": 2,
        "overnight": True,
        "travel_hours": Decimal(0),
        **facts,
    }
    return TravelAllowanceEvent(
        date(2026, 9, 8),
        days=days,
        outside_municipality=True,
        meals_lodging="none",
        **stated,
    )


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        pytest.param(_away(), "51.28", id="whole"),
        pytest.param(_away(travel_hours=Decimal(3)), "84.97", id="three-hours"),
        pytest.param(_away(harsh_site=True), "56.41", id="mountain"),
        pytest.param(_away(14, sick_days=14), "512.80", id="fourteen-days-ill"),
        pytest.param(_away(5, meals=0), "129.75", id="five-nights-in-hospital"),
    ],
)
def test_the_day_away(event: TravelAllowanceEvent, amount: str) -> None:
    """Points III, V and X.

    Three hours of travel at 85%: 33.69 more.  Mountain or underground: 51.28 x
    1.10 = 56.41.  Illness: ten days of 51.28.  Hospital: 5 x 25.95.
    """
    assert paid(run(9, event), "_evt0") == Decimal(amount)


def test_the_personale_direttivo_has_no_pay_for_the_travel() -> None:
    """Point III: "ad esclusione del personale direttivo"."""
    roles = frozenset({"personale_direttivo"})
    result = run(9, _away(travel_hours=Decimal(3)), level="7", roles=roles)

    assert paid(result, "_evt0") == Decimal("51.28")


@pytest.mark.parametrize(
    ("roles", "told"),
    [
        pytest.param(None, 1, id="not-stated"),
        pytest.param(frozenset({"stesura_linee"}), 1, id="line-worker"),
        pytest.param(frozenset(), 0, id="another-worker"),
    ],
)
def test_the_line_workers_have_a_notice(
    roles: frozenset[str] | None, told: int
) -> None:
    """Point XI a): 30% of the minimo in place of the trasferta, not computed."""
    result = run(9, _away(), roles=roles)
    notices = [i for i in result.issues if i.code == _REPLACED]

    assert len(notices) == told
    assert not any(i.blocks for i in notices)
