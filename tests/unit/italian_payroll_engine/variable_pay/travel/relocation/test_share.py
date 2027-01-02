"""Lavoro domestico art. 32 c. 2: a transfer paid a share of its first days.

"per i primi 15 giorni di assegnazione alla nuova sede di lavoro, una diaria
pari al 20% della retribuzione globale di fatto": 1500 x 20% / 30 = 10 a day.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.relocation.rules import relocated
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from tests.unit.italian_payroll_engine.variable_pay.travel.test_daily_share import _trip

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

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

    months = {"alone": "0.5", "family": "1"}
    diaria = {"rate": "0.10", "base": "pay"}

    for alone in ({"relocation_share": share}, {"relocation_months": months}):
        rules = CcnlTravelAllowance.model_validate(alone)
        assert rules.transfers_alone
        assert not rules.refunds_alone
    for both in (
        {"relocation_months": months, "daily_share": diaria},
        {"relocation_months": months, "travel_hours_share": "0.5"},
        {"travel_hours_share": "0.5"},
    ):
        assert not CcnlTravelAllowance.model_validate(both).transfers_alone
    euro = {
        "periods": [{"valid_from": "2026-01-01", "valid_until": None, "value": "1"}]
    }
    quotas = {"meal": euro, "overnight": euro}
    for wrong in ({"tfr_base": "whole"}, {"daily_share": diaria, "quotas": quotas}):
        with pytest.raises(ValidationError, match="exactly one"):
            CcnlTravelAllowance.model_validate(wrong)


def test_the_months_of_a_transfer_alone_pay_no_trasferta() -> None:
    """Multiservizi art. 29: the event of a trasferta states its diaria."""
    terms = _terms("multiservizi-anip")
    with pytest.raises(MissingRuleError, match="transfers alone"):
        relocated(_trip(), terms)

    moved = relocated(_trip(relocation=True, tfr_base=None, days=5), terms)
    assert (moved.days, moved.daily_amount, moved.tfr_base) == (1, Decimal(500), "none")
    stated = relocated(_trip(relocation=True, tfr_base="whole"), terms)
    assert stated.tfr_base == "whole"


_LOGISTICA = "logistica-trasporto-confetra-viaggiante"


def _moved(**changes: object) -> tuple[object, ...]:
    pay = (("BASE", Decimal(1500)), ("EDR_2021", Decimal(100)))
    terms = replace(_terms(_LOGISTICA), monthly_pay=Decimal(1600), pay_parts=pay)
    moved = relocated(_trip(relocation=True, tfr_base=None, **changes), terms)
    family = (moved.dependants, moved.dependent_children)
    return moved.days, moved.daily_amount, moved.tfr_base, family


@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "1500"),
        ({"dependants": 1}, "1875"),
        ({"dependants": 1, "dependent_children": 2}, "2625"),
    ],
    ids=["alone", "one", "three"],
)
def test_the_family_adds_its_share(changes: dict[str, object], daily: str) -> None:
    """Logistica art. 33 c. 4: a month once, a quarter each, the EDR left out."""
    assert _moved(**changes) == (1, Decimal(daily), "none", (0, 0))


def test_a_stated_amount_takes_the_tfr_rule_of_the_transfer() -> None:
    """The amount, the days and the family of the event stay."""
    stated = _moved(daily_amount=Decimal(50), dependants=1)

    assert stated == (2, Decimal(50), "none", (1, 0))


def test_a_stated_tfr_rule_wins() -> None:
    """The event says what enters the TFR base."""
    event = _trip(relocation=True, tfr_base="whole")

    assert relocated(event, _terms(_LOGISTICA)).tfr_base == "whole"


def test_a_trasferta_paid_by_bands_goes_on() -> None:
    """A CCNL with bands and a transfer prices the trasferta by the bands."""
    trip = _trip()

    assert relocated(trip, _terms(_LOGISTICA)) is trip
