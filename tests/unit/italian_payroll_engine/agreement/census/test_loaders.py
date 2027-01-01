"""The census of a CCNL read from the bundle, and the files it rejects."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.census import loaders
from italian_payroll_engine.errors import DataIntegrityError

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture(autouse=True)
def _fresh_cache() -> Iterator[None]:
    loaders.load_census.cache_clear()
    yield
    loaders.load_census.cache_clear()


def _serve(monkeypatch: pytest.MonkeyPatch, files: dict[str, str]) -> None:
    def read(path: str) -> str:
        if path not in files:
            raise FileNotFoundError(path)
        return files[path]

    monkeypatch.setattr(loaders, "read_resource", read)


def test_the_census_of_a_ccnl_is_read_from_its_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``census/<ccnl id>.json`` of schema 1 gives that census."""
    text = json.dumps({"schema_version": 1, "ccnl_id": "x"})
    _serve(monkeypatch, {"census/x.json": text})

    census = loaders.load_census("x")

    assert census is not None
    assert (census.ccnl_id, census.schema_version) == ("x", 1)
    assert census.requirements == ()


def test_a_ccnl_without_a_file_has_no_census(monkeypatch: pytest.MonkeyPatch) -> None:
    """Not censused yet is not an error."""
    _serve(monkeypatch, {})

    assert loaders.load_census("x") is None


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("not json", "is not JSON"),
        ('{"schema_version": 1}', "is not a valid census"),
        ('{"schema_version": 2, "ccnl_id": "x"}', "not schema 2"),
        ('{"schema_version": 1, "ccnl_id": "y"}', "not schema 1 of 'y'"),
    ],
)
def test_a_file_that_is_not_the_census_asked_for_is_rejected(
    monkeypatch: pytest.MonkeyPatch, text: str, reason: str
) -> None:
    """Broken JSON, a broken record, another schema or another CCNL."""
    _serve(monkeypatch, {"census/x.json": text})

    with pytest.raises(DataIntegrityError, match=reason):
        loaders.load_census("x")
