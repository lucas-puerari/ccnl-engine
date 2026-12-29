"""Unionmeccanica-Confapi 3 July 2017, art. 7 (pp. 41-43): the trasferta.

Verbale of 17 June 2026: 51.28 a whole day, 13.14 a meal, 25.95 a night.  The
hour of level 5 with one scatto is 2,285.84 / 173 = 13.213.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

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
    ("roles", "told", "amount"),
    [
        pytest.param(None, 1, "84.97", id="not-stated"),
        pytest.param(frozenset({"stesura_linee"}), 1, "0", id="line-worker"),
        pytest.param(frozenset(), 0, "84.97", id="another-worker"),
    ],
)
def test_the_line_workers_have_a_notice(
    roles: frozenset[str] | None, told: int, amount: str
) -> None:
    """Point XI a): the 30% "è alternativa" to the trasferta, travel included."""
    result = run(9, _away(travel_hours=Decimal(3)), roles=roles)
    assert paid(result, "_evt0") == Decimal(amount)
    notices = [i for i in result.issues if i.code == _REPLACED]

    assert len(notices) == told
    assert not any(i.blocks for i in notices)


@pytest.mark.parametrize(
    ("month", "level", "amount"),
    [
        pytest.param(9, "1", "338.66", id="level-1"),
        pytest.param(9, "5", "517.51", id="level-5"),
        pytest.param(5, "5", "502.51", id="level-5-may"),
        pytest.param(9, "8", "683.64", id="level-8"),
    ],
)
def test_the_line_workers_have_a_raise_of_the_minimo(
    month: int, level: str, amount: str
) -> None:
    """Point XI a): 30% of the minimo "al netto dell'ex indennità di contingenza".

    Table annexed to the ipotesi of 25 January 2008 (p. 42), "conglobati nei
    minimi contrattuali dal 1° luglio 1999": 511.10, 520.83 and 530.58.
    Level 1: 30% of 1,639.96 - 511.10 = 1,128.86.  Level 5: of 2,245.87 -
    520.83 = 1,725.04, and in May of 2,195.87 - 520.83 = 1,675.04.  Level 8:
    of 2,809.37 - 530.58 = 2,278.79.
    """
    roles = frozenset({"stesura_linee"})
    raised = run(month, level=level, roles=roles).period_gross
    plain = run(month, level=level, roles=frozenset()).period_gross

    assert raised - plain == Decimal(amount)


def test_the_raise_of_the_line_workers_is_in_the_thirteenth() -> None:
    """The minimo itself is raised: 517.51 more at Christmas too."""
    roles = frozenset({"stesura_linee"})
    raised = run(12, thirteenth=True, roles=roles).period_gross
    plain = run(12, thirteenth=True, roles=frozenset()).period_gross

    assert raised - plain == Decimal("517.51")


def test_an_apprentice_on_the_lines_has_the_raise_of_the_level_that_pays() -> None:
    """A level 3 apprentice of the first period is paid as level 1: 338.66."""
    first = Apprentice(0, "professionalizzante_24")
    roles = frozenset({"stesura_linee"})
    raised = run(9, level="3", apprentice=first, roles=roles).period_gross
    plain = run(9, level="3", apprentice=first, roles=frozenset()).period_gross

    assert raised - plain == Decimal("338.66")
