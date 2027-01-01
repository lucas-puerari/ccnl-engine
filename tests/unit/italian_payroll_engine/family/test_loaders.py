"""The family deduction table of a year is the one of that year."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.family import loaders

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture(autouse=True)
def _fresh_cache() -> Iterator[None]:
    loaders.load_family_deduction_rules.cache_clear()
    yield
    loaders.load_family_deduction_rules.cache_clear()


@pytest.mark.parametrize(
    ("raw", "reason"),
    [
        ({"year": 2025}, "does not match requested year=2026"),
        ({"year": 2026}, "is not a valid family deduction table"),
    ],
)
def test_a_wrong_table_is_a_data_error(
    monkeypatch: pytest.MonkeyPatch, raw: dict[str, Any], reason: str
) -> None:
    """The table of another year, or a table without its rules."""
    monkeypatch.setattr(loaders, "read_year_json", lambda _name, _year: raw)

    with pytest.raises(DataIntegrityError, match=reason):
        loaders.load_family_deduction_rules(2026)
