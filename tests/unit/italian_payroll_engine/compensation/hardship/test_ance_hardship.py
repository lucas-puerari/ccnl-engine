"""Edilizia ANCE Art. 20: the percentages of the hours worked in hardship.

Level 2 operaio, March 2026, 160 hours.  The Art. 24 point 3 hour is the
minimo and the ex contingenza over 173, (1,307.31 + 516.43) / 173 =
10.541850, plus the indennità territoriale di settore of the province:
Milano 1.35, so 11.891850; Genova and Roma carry none in the bundle.

Eight hours in water under the rain in Milano: 8 x 11.891850 x 16% =
15.22 and 8 x 11.891850 x 4% = 3.81, the pneumatic hammer (5%) absorbed.
Genova is in situazione extra: 28% and 5%, 23.61 and 4.22.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.errors import InvalidInputError

pytestmark = pytest.mark.census("edilizia-ance")

_DAY = date(2026, 3, 10)
_EIGHT = Decimal(8)


def _event(*conditions: str, **kwargs: object) -> HardshipWorkEvent:
    return HardshipWorkEvent(_DAY, _EIGHT, conditions, **kwargs)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        ({"event_date": datetime(2026, 3, 10, tzinfo=UTC)}, "event_date"),
        ({"hours": Decimal(0)}, "hours"),
        ({"hours": 8}, "hours"),
        ({"hours": Decimal(745)}, "hours"),
        ({"conditions": ()}, "conditions"),
        ({"conditions": ("a", "a")}, "conditions"),
        ({"conditions": ("Acqua",)}, "conditions"),
        ({"conditions": ("a-b",)}, "conditions"),
        ({"conditions": (1,)}, "conditions"),
        ({"conditions": "water"}, "conditions"),
        ({"local_rates": {"b": Decimal("0.1")}}, "local_rates"),
        ({"local_rates": {"a": Decimal(0)}}, "local_rates"),
        ({"local_rates": {"a": Decimal("2.01")}}, "local_rates"),
        ({"local_rates": {"a": 0.1}}, "local_rates"),
        ({"local_rates": {"a": Decimal("NaN")}}, "local_rates"),
        ({"local_rates": {"a": Decimal("Infinity")}}, "local_rates"),
        ({"local_rates": [("a", Decimal("0.1"))]}, "local_rates"),
        ({"dives": 0}, "dives"),
        ({"dives": True}, "dives"),
        ({"dive_hours": Decimal(0)}, "dive_hours"),
        ({"dive_hours": Decimal(25)}, "dive_hours"),
    ],
)
def test_the_event_rejects_invalid_fields(
    kwargs: dict[str, object], field: str
) -> None:
    """Every field is checked against its type and range."""
    values: dict[str, object] = {
        "event_date": _DAY,
        "hours": _EIGHT,
        "conditions": ("a",),
    } | kwargs
    with pytest.raises(InvalidInputError) as error:
        HardshipWorkEvent(**values)  # type: ignore[arg-type]

    assert (error.value.code, error.value.field, error.value.feature) == (
        "invalid_input",
        f"HardshipWorkEvent.{field}",
        "hardship_allowance",
    )


def test_the_event_keeps_its_valid_fields() -> None:
    """A list of conditions is stored as a tuple, the rates frozen."""
    rates = {"a": Decimal(2)}
    event = HardshipWorkEvent(
        _DAY,
        Decimal(744),
        ["a", "b"],  # type: ignore[arg-type]
        rates,
        dives=1,
        dive_hours=Decimal(24),
    )

    rates["a"] = Decimal(1)
    assert (event.hours, event.dives, event.dive_hours) == (
        Decimal(744),
        1,
        Decimal(24),
    )
    assert event.conditions == ("a", "b")
    assert event.local_rates == {"a": Decimal(2)}
    with pytest.raises(TypeError):
        event.local_rates["a"] = Decimal(1)  # type: ignore[index]
    plain = _event("a")
    assert (plain.local_rates, plain.dives, plain.dive_hours) == ({}, None, None)
