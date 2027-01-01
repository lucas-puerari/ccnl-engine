"""Validation of the impatriati request."""

from datetime import date

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime


@pytest.mark.parametrize(
    ("fields", "field"),
    [
        ({"started_on": "2026-01-01"}, "ImpatriatiRegime.started_on"),
        (
            {"started_on": date(2026, 1, 1), "minor_child": 1},
            "ImpatriatiRegime.minor_child",
        ),
    ],
)
def test_invalid_fields_identify_the_request(
    fields: dict[str, object], field: str
) -> None:
    """Invalid dates and booleans identify their field and feature."""
    with pytest.raises(InvalidInputError) as caught:
        ImpatriatiRegime(**fields)  # type: ignore[arg-type]
    assert (caught.value.field, caught.value.feature) == (field, "impatriati_regime")
