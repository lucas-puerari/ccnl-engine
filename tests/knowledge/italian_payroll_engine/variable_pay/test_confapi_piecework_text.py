"""Unionmeccanica-Confapi 3 July 2017, art. 37 (pp. 109-112): the piecework.

At least 1.1% of the minimo at the third category and 1.2% at the fifth, 1.3%
and 1.5% in the goldsmiths' firms.  Minimi of June 2026: level 3 2,009.48,
level 5 2,245.87; with the scatto and the EDR a level 5 has 2,285.84.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent, PieceworkEvent
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_DAY = date(2026, 9, 30)
_MONTH = PieceworkEvent(_DAY, Decimal(173), Decimal(0))
_GOLD = frozenset({"oreficeria"})


@pytest.mark.parametrize(
    ("level", "roles", "least", "told"),
    [
        pytest.param("3", frozenset(), "22.10", 0, id="third"),
        pytest.param("5", frozenset(), "26.95", 0, id="fifth"),
        pytest.param("7", frozenset(), "0", 0, id="seventh-has-none"),
        pytest.param("3", _GOLD, "26.12", 0, id="third-goldsmith"),
        pytest.param("5", _GOLD, "33.69", 0, id="fifth-goldsmith"),
        pytest.param("6", _GOLD, "0", 0, id="sixth-goldsmith-has-none"),
        pytest.param("3", None, "22.10", 1, id="third-role-not-stated"),
        pytest.param("6", None, "28.90", 0, id="sixth-has-one-table"),
    ],
)
def test_the_least_profit_of_a_month(
    level: str, roles: frozenset[str] | None, least: str, told: int
) -> None:
    """Point 2: 2,009.48 x 1.1% = 22.10 and x 1.3% = 26.12, for 173 hours."""
    result = run(9, _MONTH, level=level, roles=roles)
    notices = [i for i in result.issues if i.code == "piecework_other_minimum"]

    assert paid(result, "_piecework_minimum") == Decimal(least)
    assert len(notices) == told
    assert not any(i.blocks for i in notices)


@pytest.mark.parametrize(
    ("kind", "average", "amount"),
    [
        pytest.param("settling", "0.50", "20.00", id="settling"),
        pytest.param("settling", "0.10", "5.11", id="settling-under-the-minimum"),
        pytest.param("average", "0.50", "20.00", id="moved-to-time-work"),
        pytest.param("average", "0.10", "4.00", id="moved-on-a-low-average"),
    ],
)
def test_the_average_of_the_quarter_before(
    kind: str, average: str, amount: str
) -> None:
    """Points 10 and 19: 40 hours at the whole average of 0.50, 20.00.

    A settling tariff has the minimum too, 2,009.48 / 173 x 1.1% x 40 = 5.11.
    """
    event = PieceworkEvent(
        _DAY,
        Decimal(40),
        Decimal(0),
        kind,  # type: ignore[arg-type]
        average_profit=Decimal(average),
    )
    result = run(9, event, level="3", roles=frozenset())

    suffix = "average" if kind == "average" else "minimum"
    assert paid(result, f"_piecework_{suffix}") == Decimal(amount)


def test_the_premiums_of_a_pieceworker() -> None:
    """P. 101: ten hours, 2,285.84 / 173 x 1.20 x 10 = 158.56.

    The minimum profit adds 2,245.87 x 1.2% / 173 x 20% x 10 = 0.31.
    """
    event = OvertimeEvent(_DAY, Decimal(10))

    assert paid(run(9, event, roles=frozenset()), "_evt0") == Decimal("158.56")
    roles = frozenset({"cottimista"})
    assert paid(run(9, event, roles=roles), "_evt0") == Decimal("158.87")


def test_an_apprentice_is_not_paid_by_piecework() -> None:
    """P. 45: "L'apprendista non potrà essere retribuito a cottimo"."""
    with pytest.raises(InvalidInputError, match="apprentice"):
        run(9, _MONTH, apprentice=Apprentice(0, "professionalizzante_36"))


@pytest.mark.parametrize(
    ("day", "hours", "thirteenth", "amount"),
    [
        pytest.param(date(2026, 12, 20), "173", True, "86.50", id="thirteenth"),
        pytest.param(date(2026, 8, 10), "40", False, "20.00", id="ferie"),
    ],
)
def test_the_average_of_the_quarter_in_the_hours_not_worked(
    day: date, hours: str, thirteenth: bool, amount: str
) -> None:
    """Arts. 33 (p. 106) and 42 (p. 119): the average of 0.50 an hour."""
    event = PieceworkEvent(
        day, Decimal(hours), Decimal(0), "average", average_profit=Decimal("0.50")
    )
    result = run(day.month, event, thirteenth=thirteenth, roles=frozenset())
    assert paid(result, "_piecework_average") == Decimal(amount)
