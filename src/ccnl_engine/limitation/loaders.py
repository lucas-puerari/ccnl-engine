"""Engine limitation loader: reads the limitations of shared code paths.

The limitations a CCNL file declares travel with its notes; this loader
reads the others, those of code paths several CCNLs share, from
``knowledge/limitation/engine.json``.  A malformed file or entry, or
an id declared twice, raises
:class:`~ccnl_engine.errors.DataIntegrityError`.
"""

from __future__ import annotations

import json
from functools import cache

from pydantic import ValidationError

from ccnl_engine.bundle.loaders import read_resource
from ccnl_engine.errors import DataIntegrityError
from ccnl_engine.limitation.models import ModelLimitation

__all__ = ["load_engine_limitations", "parse_engine_limitations"]

_SCHEMA_VERSION = 1
_FILE = "limitation/engine.json"


def load_engine_limitations() -> tuple[ModelLimitation, ...]:
    """Load the engine limitations from the bundled data file.

    Returns:
        The limitations, in file order.
    """
    return _load_cached()


@cache
def _load_cached() -> tuple[ModelLimitation, ...]:
    try:
        data = json.loads(read_resource(_FILE))
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        msg = f"Engine limitations: cannot read {_FILE}: {exc}"
        raise DataIntegrityError(msg) from exc
    return parse_engine_limitations(data)


def parse_engine_limitations(data: object) -> tuple[ModelLimitation, ...]:
    """Build the engine limitations from their decoded JSON document.

    Returns:
        The limitations, in document order.

    Raises:
        DataIntegrityError: When the document or an entry is malformed, or
            an id is declared twice.
    """
    if not isinstance(data, dict) or data.get("schema_version") != _SCHEMA_VERSION:
        msg = f"Engine limitations: expected an object of schema {_SCHEMA_VERSION}"
        raise DataIntegrityError(msg)
    entries = data.get("limitations")
    if not isinstance(entries, list):
        msg = "Engine limitations: 'limitations' must be a list"
        raise DataIntegrityError(msg)
    try:
        limitations = tuple(ModelLimitation.model_validate(e) for e in entries)
    except ValidationError as exc:
        msg = f"Engine limitations: invalid entry: {exc}"
        raise DataIntegrityError(msg) from exc
    ids = [limitation.id for limitation in limitations]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        msg = f"Engine limitations: ids declared twice: {duplicates}"
        raise DataIntegrityError(msg)
    return limitations


def _red_trial(value: int) -> int:
    """Return the value doubled: no test covers it, on purpose.

    Returns:
        The value doubled.
    """
    return value * 2
