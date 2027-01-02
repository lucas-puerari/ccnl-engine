"""Caller-selected all-inclusive hourly pay of short-engagement workers.

Art. 155(3) replacement table, 2024 renewal p. 44: level 5 from May 2026
is 14.85 an hour. Five hours give 5 x 14.85 = 74.25; without the
caller-stated role the normal monthly minimum applies instead.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.models import HourlyPay
from italian_payroll_engine.compensation.proration.hourly.rules import (
    hourly_ratio,
    selected_hourly_rate,
)
from italian_payroll_engine.inputs import (
    WeeklyHours,
)

pytestmark = pytest.mark.legal_scenario


def test_hourly_rate_table_requires_a_selection_and_unique_rows() -> None:
    """A role table cannot omit all selectors or repeat a role/level pair."""
    spec = load_ccnl("turismo-federalberghi-alberghi-minori").parameters.hourly_pay
    assert spec is not None
    payload = spec.model_dump()
    with pytest.raises(
        ValueError, match="needs categories, levels, every_worker or rates"
    ):
        HourlyPay.model_validate(
            payload | {"rates": (), "categories": (), "subsector_rise": None}
        )
    with pytest.raises(ValueError, match="minimum per service requires"):
        HourlyPay.model_validate(payload | {"minimum_service_provenance": None})
    with pytest.raises(ValueError, match="repeat a role and level"):
        HourlyPay.model_validate(payload | {"rates": (spec.rates[0], spec.rates[0])})


def test_role_selection_and_hourly_divisor_share() -> None:
    """A role and matching level select the rate; 20/40 hours halve the divisor."""
    spec = load_ccnl("turismo-federalberghi-alberghi-minori").parameters.hourly_pay
    assert spec is not None
    assert selected_hourly_rate(spec, None, "5") is None
    assert selected_hourly_rate(spec, frozenset(), "5") is None
    assert selected_hourly_rate(spec, frozenset({"extra"}), "unknown") is None
    assert selected_hourly_rate(spec, frozenset({"other"}), "5") is None
    assert selected_hourly_rate(spec, frozenset({"extra"}), "5") == spec.rates[1]
    twenty, forty = WeeklyHours(Decimal(20)), WeeklyHours(Decimal(40))
    assert hourly_ratio(twenty, forty) == Decimal("0.5")
    assert hourly_ratio(forty, forty) == 1
    assert hourly_ratio(None, forty) == 1
    assert hourly_ratio(twenty, None) == 1


@pytest.mark.parametrize("field", ["subsector_rise", "rates_price_supplements"])
def test_what_acts_on_the_rates_needs_them(field: str) -> None:
    """A pay by category with no rate has nothing to raise nor to price with."""
    spec = load_ccnl("turismo-federalberghi-alberghi-minori").parameters.hourly_pay
    assert spec is not None
    bare = spec.model_dump() | {
        "rates": (),
        "every_worker": True,
        "subsector_rise": None,
    }
    assert HourlyPay.model_validate(bare).rates == ()
    stated = {"subsector_rise": spec.subsector_rise, "rates_price_supplements": True}
    with pytest.raises(
        ValueError,
        match="Value error, a sub-sector rise or a supplement hour needs rates",
    ):
        HourlyPay.model_validate(bare | {field: stated[field]})
