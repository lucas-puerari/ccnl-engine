"""The sum a damage charges and the facts its measure lacks."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.personal_withholding.damage.inputs import (
    DamageClaim,
    DamagedThing,
)
from italian_payroll_engine.personal_withholding.damage.rules import (
    charged,
    unknown_facts,
)

_RULES = load_ccnl("logistica-trasporto-confetra").work_rules
assert _RULES is not None
assert _RULES.damage_charge is not None
_RULE = _RULES.damage_charge
_HEAVY, _LIGHT, _OTHER = (
    DamagedThing.HEAVY_VEHICLE,
    DamagedThing.LIGHT_VEHICLE,
    DamagedThing.OTHER,
)


@pytest.mark.parametrize(
    ("claim", "damage", "sum_charged"),
    [
        (DamageClaim(), "1000", "1000"),
        (DamageClaim(), "1000.02", "750.02"),
        (DamageClaim(), "6700", "5000"),
        (DamageClaim(_OTHER), "3000", "2250"),
        (DamageClaim(_HEAVY), "3000", "3000"),
        (DamageClaim(_HEAVY), "20004", "15000"),
        (DamageClaim(_HEAVY, event_in_year=1), "3000", "3000"),
        (DamageClaim(_LIGHT, event_in_year=1), "3000", "0"),
        (DamageClaim(_LIGHT, event_in_year=2), "3000", "1950"),
        (DamageClaim(_LIGHT, event_in_year=3), "3000", "2250"),
        (DamageClaim(_LIGHT), "3000", "2250"),
        (DamageClaim(_LIGHT, gross_fault=True, event_in_year=1), "9000", "9000"),
        (DamageClaim(excess=Decimal(500)), "9000", "500"),
        (DamageClaim(excess=Decimal(9500)), "9000", "5000"),
        (DamageClaim(gross_fault=True, excess=Decimal(500)), "9000", "500"),
        (DamageClaim(acknowledged=True), "999.99", "749.99"),
        (DamageClaim(acknowledged=True), "1000", "1000"),
        (DamageClaim(_LIGHT, event_in_year=2, acknowledged=True), "800", "520"),
        (DamageClaim(acknowledged=True, excess=Decimal(400)), "800", "300"),
    ],
)
def test_the_sum_charged(claim: DamageClaim, damage: str, sum_charged: str) -> None:
    """By the thing, the number in the year, the excess and the signature."""
    assert charged(_RULE, claim, Decimal(damage)) == Decimal(sum_charged)


@pytest.mark.parametrize(
    ("claim", "names"),
    [
        (DamageClaim(), ("gross_fault", "thing")),
        (DamageClaim(gross_fault=True), ()),
        (DamageClaim(_LIGHT), ("gross_fault", "event_in_year")),
        (DamageClaim(_LIGHT, gross_fault=False, event_in_year=2), ()),
        (DamageClaim(_HEAVY, gross_fault=False), ()),
        (DamageClaim(gross_fault=False), ("thing",)),
    ],
)
def test_the_facts_left_out(claim: DamageClaim, names: tuple[str, ...]) -> None:
    """Those the charge depends on."""
    assert unknown_facts(_RULE, claim) == names


def test_the_number_in_the_year_needs_a_clause() -> None:
    """Without shares for the first damages the number changes nothing."""
    plain = _RULE.model_copy(update={"light_vehicle_shares": ()})

    assert unknown_facts(plain, DamageClaim(_LIGHT, gross_fault=False)) == ()


@pytest.mark.parametrize(
    ("facts", "field"),
    [
        ({"thing": "lorry"}, "DamageClaim.thing"),
        ({"gross_fault": 1}, "DamageClaim.gross_fault"),
        ({"acknowledged": None}, "DamageClaim.acknowledged"),
        ({"excess": Decimal(0)}, "DamageClaim.excess"),
        ({"event_in_year": 0}, "DamageClaim.event_in_year"),
    ],
)
def test_a_field_of_another_type_is_refused(
    facts: dict[str, object], field: str
) -> None:
    """Each names its field."""
    with pytest.raises(InvalidInputError, match=field) as error:
        DamageClaim(**facts)  # type: ignore[arg-type]
    assert error.value.feature == "personal_withholdings"


def test_the_thing_is_read_from_its_value() -> None:
    """The string of an interchange document."""
    claim = DamageClaim("heavy_vehicle")  # type: ignore[arg-type]

    assert claim.thing is DamagedThing.HEAVY_VEHICLE
