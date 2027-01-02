"""A TFR table that is not one of the year asked for is a fault of the data."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.sector.raw.loaders import read_year_json
from italian_payroll_engine.severance import loaders
from italian_payroll_engine.severance.settlement.models import TfrSettlementRules


def _load(
    monkeypatch: pytest.MonkeyPatch, changes: dict[str, object]
) -> TfrSettlementRules | None:
    """Load the settlement table of 2026 as a file with ``changes``.

    Returns:
        The rules, when the changed file is still a valid one.
    """
    raw = read_year_json("severance/settlement/2026.json", 2026)
    monkeypatch.setattr(loaders, "read_year_json", lambda _n, _y: {**raw, **changes})
    return loaders._load_year_file(
        "severance/settlement", 2026, TfrSettlementRules, "TFR settlement table"
    )


def test_loads_settlement_table_for_requested_year() -> None:
    """The bundled 2026 table uses the statutory multiplier of twelve."""
    rules = loaders._load_year_file(
        "severance/settlement", 2026, TfrSettlementRules, "TFR settlement table"
    )
    assert rules is not None
    assert rules.year == 2026
    assert rules.reference_income.multiplier == Decimal(12)


def test_an_invalid_table_names_the_file_and_the_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An unknown key is refused by the model."""
    with pytest.raises(DataIntegrityError) as error:
        _load(monkeypatch, {"unknown_key": 1})

    assert str(error.value).startswith(
        "severance/settlement/2026.json is not a valid TFR settlement table: "
    )
    assert "unknown_key" in str(error.value)


def test_a_table_of_another_year_names_both_years(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The file of 2026 that says 2025."""
    with pytest.raises(DataIntegrityError) as error:
        _load(monkeypatch, {"year": 2025})

    assert str(error.value).startswith(
        "severance/settlement/2026.json year=2025 does not match requested year=2026"
    )
