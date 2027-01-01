"""Hand oracle: the AGIDAE Scuola allowance of a mission of several days.

CCNL AGIDAE Scuola 2024-2027, art. 36 c. 2 (p. 24): "Allo stesso personale,
impegnato per più giorni, verrà inoltre riconosciuta un'indennità di 50,00
euro lordi al giorno"; c. 3 sends a one-day outing to the hours of art. 49.
A mission of 3 days paid as one block: 3 x 50.00 = 150.00; of 2 days abroad:
2 x 50.00 = 100.00; of 1 day: 0.  No TFR rule: the event states it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from italian_payroll_engine.working_time.travel.rules import short_mission

pytestmark = pytest.mark.census("scuole-private-agidae")


_DAY = date(2026, 3, 10)


def _trip(**changes: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 1,
        "hours_away": Decimal(24),
        "outside_municipality": True,
        "meals_lodging": "both",
        "tfr_base": "none",
        **changes,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _rules(days_from: int | None) -> CcnlTravelAllowance:
    series = {
        "periods": [{"valid_from": "2024-01-01", "valid_until": None, "value": "50.00"}]
    }
    band = TravelAllowanceBand.model_validate({
        "hours_from": "0",
        "italy": series,
        "abroad": series,
    })
    return CcnlTravelAllowance(bands=(band,), mission_days_from=days_from)


@pytest.mark.parametrize(
    ("days_from", "mission_days", "short"),
    [(None, None, False), (2, 1, True), (2, 2, False), (3, 2, True), (3, 3, False)],
)
def test_the_mission_is_short_below_the_days_of_the_ccnl(
    days_from: int | None, mission_days: int | None, *, short: bool
) -> None:
    """Short when the mission spans fewer days than the CCNL pays; none without."""
    event = _trip(mission_days=mission_days)
    assert short_mission(event, _rules(days_from)) is short


def test_the_ccnl_days_are_at_least_two() -> None:
    """A threshold of one day would gate nothing."""
    with pytest.raises(ValidationError, match="mission_days_from"):
        _rules(1)


@pytest.mark.parametrize("value", [0, True, "2"])
def test_the_mission_days_are_a_positive_int(value: object) -> None:
    """Zero, a bool or a string is rejected."""
    with pytest.raises(InvalidInputError, match="mission_days"):
        _trip(mission_days=value)
