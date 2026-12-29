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

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from italian_payroll_engine.working_time.travel.quotas import short_mission
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

pytestmark = pytest.mark.census("scuole-private-agidae")


_DAY = date(2026, 3, 10)
_AGIDAE = ("scuole-private-agidae", "L4")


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


def _paid(event: TravelAllowanceEvent) -> tuple[Decimal, Decimal, object]:
    result = _run(event, ccnl=_AGIDAE)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    (item,) = (i for i in result.pay_items if i.item_id.endswith("_evt0"))
    daily = decision.inputs["daily_amount"]
    assert isinstance(daily, Decimal)
    return daily, item.amount, decision.inputs.get("mission_days")


@pytest.mark.parametrize(
    ("changes", "daily", "gross"),
    [
        ({"days": 3, "mission_days": 3}, "50.00", "150.00"),
        ({"days": 2, "mission_days": 2, "abroad": True}, "50.00", "100.00"),
        ({"days": 1, "mission_days": 4}, "50.00", "50.00"),
        ({"days": 1, "mission_days": 1, "hours_away": Decimal(10)}, "0", "0.00"),
    ],
    ids=["three-days", "two-days-abroad", "one-day-of-a-longer-one", "one-day"],
)
def test_fifty_euros_a_day_of_a_mission_of_several_days(
    changes: dict[str, object], daily: str, gross: str
) -> None:
    """3 x 50 = 150; 2 x 50 = 100 abroad too; 1 x 50 of a 4-day one; 0 for 1."""
    event = _trip(**changes)
    assert _paid(event) == (Decimal(daily), Decimal(gross), str(event.mission_days))


def test_unstated_mission_days_are_rejected() -> None:
    """The CCNL pays by the days of the mission: the event must state them."""
    with pytest.raises(MissingRuleError, match="calendar days of the whole mission"):
        _run(_trip(days=2), ccnl=_AGIDAE)


def test_a_stated_daily_amount_needs_no_mission_days() -> None:
    """An employer amount is a fact: 2 x 30 = 60, no CCNL gate."""
    result = _run(_trip(days=2, daily_amount=Decimal(30)), ccnl=_AGIDAE)
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance" and "days" in d.inputs
    )
    assert decision.inputs["daily_amount"] == Decimal(30)
    assert "mission_days" not in decision.inputs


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
