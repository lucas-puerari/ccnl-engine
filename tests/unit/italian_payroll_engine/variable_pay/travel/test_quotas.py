"""A trasferta paid by meals and lodging: Federmeccanica art. 7.

From 1 June 2025 (verbale of 12 June 2025): "Trasferta intera" 50,33,
"Quota per il pasto meridiano o serale" 12,99, "Quota per il
pernottamento" 24,35.  March 2026 pays them.
"""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_DAY = date(2026, 3, 10)


def _trip(**changes: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 2,
        "outside_municipality": True,
        "meals_lodging": "none",
        "meals": 2,
        "overnight": True,
        **changes,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def test_the_meals_are_zero_to_two() -> None:
    """A day has at most two meals."""
    with pytest.raises(InvalidInputError, match="meals"):
        _trip(meals=3)
    with pytest.raises(InvalidInputError, match="overnight"):
        _trip(overnight="yes")


def test_bands_or_quotas_exactly_one() -> None:
    """A travel allowance has hours bands or quotas, not both or none."""
    with pytest.raises(ValidationError, match="exactly one"):
        CcnlTravelAllowance.model_validate({})
