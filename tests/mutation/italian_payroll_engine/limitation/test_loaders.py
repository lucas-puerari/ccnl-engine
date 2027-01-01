"""Diagnostics for malformed engine limitation documents."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.limitation.loaders import (
    _load_cached,
    load_engine_limitations,
    parse_engine_limitations,
)

if TYPE_CHECKING:
    from collections.abc import Callable


def test_invalid_schema_reports_expected_version() -> None:
    """The schema diagnostic identifies the supported version."""
    with pytest.raises(DataIntegrityError) as error:
        parse_engine_limitations([])
    assert str(error.value) == "Engine limitations: expected an object of schema 1"


def test_non_list_limitations_reports_field() -> None:
    """The list diagnostic names the invalid field exactly."""
    with pytest.raises(DataIntegrityError) as error:
        parse_engine_limitations({"schema_version": 1, "limitations": {}})
    assert str(error.value) == "Engine limitations: 'limitations' must be a list"


def test_invalid_entry_reports_validation_error() -> None:
    """A validation failure has an entry diagnostic and preserves its cause."""
    with pytest.raises(DataIntegrityError) as error:
        parse_engine_limitations({"schema_version": 1, "limitations": [{}]})
    assert str(error.value).startswith("Engine limitations: invalid entry: ")
    assert error.value.__cause__ is not None


def test_duplicate_ids_are_identified() -> None:
    """Duplicate identifiers are included in the diagnostic."""
    entry = {
        "id": "engine_path",
        "capability": "base_salary",
        "variant": "engine_path",
        "summary": "what differs",
        "monetary_impact": "yes",
        "rulesets": ["ccnl-a"],
        "applies_when": {"trigger": "path"},
        "source": "module",
        "remediation": "fix it",
    }
    with pytest.raises(DataIntegrityError) as error:
        parse_engine_limitations({"schema_version": 1, "limitations": [entry, entry]})
    assert str(error.value) == "Engine limitations: ids declared twice: ['engine_path']"


def _missing(_: str) -> str:
    msg = "gone"
    raise FileNotFoundError(msg)


@pytest.mark.parametrize(
    ("reader", "cause"),
    [(_missing, FileNotFoundError), (lambda _: "{", json.JSONDecodeError)],
    ids=["missing", "not-json"],
)
def test_a_file_that_cannot_be_read_is_named(
    monkeypatch: pytest.MonkeyPatch,
    reader: Callable[[str], str],
    cause: type[Exception],
) -> None:
    """The diagnostic names the data file and keeps the cause."""
    monkeypatch.setattr(
        "italian_payroll_engine.limitation.loaders.read_resource", reader
    )
    _load_cached.cache_clear()
    with pytest.raises(DataIntegrityError) as error:
        load_engine_limitations()
    assert str(error.value).startswith(
        "Engine limitations: cannot read limitation/engine.json: "
    )
    assert isinstance(error.value.__cause__, cause)
