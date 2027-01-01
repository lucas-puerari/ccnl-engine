"""The national holidays, and the file that is not their list."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.calendar.holiday import loaders
from italian_payroll_engine.errors import DataIntegrityError

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture(autouse=True)
def _fresh_cache() -> Iterator[None]:
    loaders.load_national_holidays.cache_clear()
    yield
    loaders.load_national_holidays.cache_clear()


@pytest.mark.parametrize("text", ["not json", '{"schema_version": 1}', None])
def test_a_missing_or_malformed_list_is_a_data_error(
    monkeypatch: pytest.MonkeyPatch, text: str | None
) -> None:
    """Broken JSON, a list without holidays, no file."""

    def read(path: str) -> str:
        if text is None:
            raise FileNotFoundError(path)
        return text

    monkeypatch.setattr(loaders, "read_resource", read)

    with pytest.raises(DataIntegrityError, match="not a valid list"):
        loaders.load_national_holidays()
