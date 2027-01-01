"""The hardship items and their checks."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.compensation.hardship.models import (
    HardshipAllowances,
    HardshipItem,
)
from italian_payroll_engine.period.services import bundled_repository


def _ance() -> HardshipAllowances:
    spec = bundled_repository().load_ccnl("edilizia-ance").parameters.hourly_pay
    assert spec is not None
    assert spec.hardship is not None
    return spec.hardship


def test_an_extra_column_needs_the_national_one() -> None:
    """A territorially set rate has no extra column."""
    with pytest.raises(ValidationError, match="extra column"):
        HardshipItem(code="a", description="a", extra_rate=Decimal("0.1"))


def test_a_cap_is_of_a_territorial_rate() -> None:
    """A rate of the CCNL takes no cap."""
    with pytest.raises(ValidationError, match="cap"):
        HardshipItem(
            code="a", description="a", rate=Decimal("0.1"), local_cap=Decimal("0.2")
        )


def test_the_items_have_distinct_codes() -> None:
    """Two items of the same code are rejected."""
    item = HardshipItem(code="a", description="a", rate=Decimal("0.1"))
    provenance = _ance().provenance
    with pytest.raises(ValidationError, match="repeat a code"):
        HardshipAllowances(items=(item, item), provenance=provenance)


def test_the_ance_items() -> None:
    """The columns, the caps, the cumulative shares and the TFR of Art. 20."""
    rules = _ance()
    rain = rules.item("pioggia_neve")
    water = rules.item("lavori_in_acqua")
    gallery = rules.item("galleria_fronte")
    diver = rules.item("palombaro")

    assert rules.item("lavori_in_aria") is None
    assert rain is not None
    assert (rain.rate, rain.extra_rate, rain.cumulative) == (
        Decimal("0.04"),
        Decimal("0.05"),
        True,
    )
    assert water is not None
    assert (water.rate, water.extra_rate, water.tfr_relevant) == (
        Decimal("0.16"),
        Decimal("0.28"),
        False,
    )
    assert gallery is not None
    assert (gallery.rate, gallery.local_cap, gallery.tfr_relevant) == (
        None,
        Decimal("0.46"),
        True,
    )
    assert diver is not None
    assert diver.dive_day
    assert len(rules.items) == 35
    assert rules.extra_provinces == frozenset({
        "IT-BO",
        "IT-FE",
        "IT-GE",
        "IT-SP",
        "IT-LE",
        "IT-MO",
        "IT-PR",
        "IT-PC",
        "IT-RA",
        "IT-SV",
    })
    assert rules.base_allowances == ("CONTINGENZA", "its")
    assert rules.include_individual
    assert (rules.day_hours, rules.dive_hours) == (Decimal(8), Decimal("1.5"))
