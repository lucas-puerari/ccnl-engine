"""A diaria that is a share of the daily pay: Commercio art. 179.

"una diaria non inferiore al doppio della quota giornaliera della
retribuzione di fatto di cui all'art. 208; qualora non vi sia pernottamento
fuori sede la diaria verrà ridotta di un terzo".  Level 4 in March 2026:
(1257.46 + 524.22) x 2 / 26 = 137.05 a day; 91.37 without the night away.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)

_DAY = date(2026, 3, 10)


def _trip(**changes: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 2,
        "outside_municipality": True,
        "meals_lodging": "none",
        "overnight": True,
        "tfr_base": "none",
        **changes,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _daily(event: TravelAllowanceEvent) -> Decimal:
    result = _run(event, ccnl=("commercio-confcommercio", "4"))
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "137.05"),
        ({"overnight": False}, "91.37"),
        ({"habitual_travel": True}, "123.35"),
        ({"mission_over_month": True, "overnight": False}, "82.23"),
    ],
    ids=["night-away", "no-night", "habitual", "long-no-night"],
)
def test_twice_the_daily_pay_less_its_discounts(
    changes: dict[str, object], daily: str
) -> None:
    """A third less without the night away; 10% less for habitual or long travel."""
    assert _daily(_trip(**changes)) == Decimal(daily)


def test_the_night_away_is_a_fact_the_event_states() -> None:
    """The CCNL lowers the diaria without it: unstated, the run stops."""
    with pytest.raises(MissingRuleError, match="overnight stay"):
        _daily(_trip(overnight=None))
