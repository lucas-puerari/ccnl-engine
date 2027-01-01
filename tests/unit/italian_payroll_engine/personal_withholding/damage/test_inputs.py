"""Validation of damage claim facts."""

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.personal_withholding.damage.inputs import DamageClaim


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
def test_invalid_facts_identify_the_field(facts: dict[str, object], field: str) -> None:
    """The structured error identifies both field and feature."""
    with pytest.raises(InvalidInputError) as error:
        DamageClaim(**facts)  # type: ignore[arg-type]
    assert error.value.field == field
    assert error.value.feature == "personal_withholdings"
