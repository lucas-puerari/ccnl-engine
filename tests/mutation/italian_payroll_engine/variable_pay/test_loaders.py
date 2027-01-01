"""The variable pay rules of a year come from the file of that year."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.variable_pay import loaders

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture(autouse=True)
def _fresh_cache() -> Iterator[None]:
    loaders.load_variable_pay_rules.cache_clear()
    yield
    loaders.load_variable_pay_rules.cache_clear()


def test_the_file_of_another_year_is_a_data_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Its thresholds would tax the payments of the wrong year."""
    monkeypatch.setattr(loaders, "read_year_json", lambda _name, _year: {"year": 2025})

    with pytest.raises(DataIntegrityError, match="requested year=2026"):
        loaders.load_variable_pay_rules(2026)
