"""The variable pay rules of a year come from the file of that year."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.sector.raw.loaders import read_year_json
from italian_payroll_engine.variable_pay import loaders

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture(autouse=True)
def _fresh_cache() -> Iterator[None]:
    loaders.load_variable_pay_rules.cache_clear()
    yield
    loaders.load_variable_pay_rules.cache_clear()


def test_site_meal_discards_description_and_loads_daily_cap() -> None:
    """The 2026 site-meal exemption is 5.29 per day."""
    raw = read_year_json("variable_pay/2026.json", 2026)
    rules = loaders._site_meal(raw["site_meal"])
    assert rules is not None
    assert rules.daily_cap == Decimal("5.29")


def test_the_file_of_another_year_is_a_data_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Its thresholds would tax the payments of the wrong year."""
    monkeypatch.setattr(loaders, "read_year_json", lambda _name, _year: {"year": 2025})

    with pytest.raises(DataIntegrityError, match="requested year=2026"):
        loaders.load_variable_pay_rules(2026)
