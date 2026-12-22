"""Lavoro domestico art. 32 c. 2: a transfer paid a share of its first days.

"per i primi 15 giorni di assegnazione alla nuova sede di lavoro, una diaria
pari al 20% della retribuzione globale di fatto": 1500 x 20% / 30 = 10 a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.errors import MissingRuleError
from ccnl_engine.types import present
from ccnl_engine.variable_pay.travel.relocation.rules import relocated
from ccnl_engine.variable_pay.travel.terms import TravelTerms
from ccnl_engine.working_time.travel.models import CcnlTravelAllowance
from tests.mutation.ccnl_engine.variable_pay.travel.test_daily_share import _trip

if TYPE_CHECKING:
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

_HOURLY = "lavoro-domestico-non-convivente"
_LIVE_IN = "lavoro-domestico-convivente"


def _terms(ccnl_id: str) -> TravelTerms:
    return TravelTerms(
        present(load_ccnl(ccnl_id).work_rules).travel_allowance,
        "test",
        monthly_minimum=Decimal(900),
        monthly_pay=Decimal(1500),
        hourly=cast("HourlyTerms", SimpleNamespace(level_code="BS")),
    )


@pytest.mark.parametrize("ccnl_id", [_HOURLY, _LIVE_IN])
@pytest.mark.parametrize(
    ("days", "paid"), [(1, 1), (15, 15), (16, 15)], ids=["one", "last", "beyond"]
)
def test_the_first_fifteen_days_are_paid(ccnl_id: str, days: int, paid: int) -> None:
    """The global pay, not the minimum, over thirtieths."""
    moved = relocated(_trip(relocation=True, days=days), _terms(ccnl_id))

    assert (moved.days, moved.daily_amount) == (paid, Decimal(10))


def test_a_stated_diaria_is_kept() -> None:
    """The amount of the event wins, for its own days."""
    event = _trip(relocation=True, days=20, daily_amount=Decimal(50))

    assert relocated(event, _terms(_HOURLY)) is event


def test_a_trasferta_is_not_a_transfer() -> None:
    """Without a diaria of the trasferta the event must state one."""
    with pytest.raises(MissingRuleError, match="transfers alone") as error:
        relocated(_trip(), _terms(_HOURLY))
    assert error.value.as_of == date(2026, 3, 10)
    assert error.value.feature == "travel_allowance"

    stated = _trip(daily_amount=Decimal(50))
    assert relocated(stated, _terms(_HOURLY)) is stated
    trip = _trip()
    assert relocated(trip, _terms(_LIVE_IN)) is trip
    assert relocated(trip, _terms("commercio-confcommercio")) is trip
    assert relocated(trip, None) is trip
    assert relocated(trip, TravelTerms(None, "test")) is trip


def test_an_allowance_needs_one_clause() -> None:
    """A rule without amounts is refused; the share of a transfer is one."""
    share = {"rate": "0.20", "divisor": "30", "max_days": 15}

    assert CcnlTravelAllowance.model_validate({"relocation_share": share})
    with pytest.raises(ValidationError, match="exactly one"):
        CcnlTravelAllowance.model_validate({"tfr_base": "whole"})
