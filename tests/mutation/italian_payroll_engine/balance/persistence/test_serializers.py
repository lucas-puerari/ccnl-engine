"""Reading the envelope of a stored state: what it keeps, adds and refuses."""

from __future__ import annotations

import json
from functools import partial

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence.models import (
    SchemaMigration,
    StateOrigin,
    StateProducer,
    StoredState,
)
from italian_payroll_engine.balance.persistence.serializers import (
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.version import __version__

_CURRENT = PeriodState.SCHEMA_VERSION
_PRODUCER = StateProducer(StateOrigin.ENGINE, "0.5.0", "audit-synthetic")
_PRODUCER_JSON = {
    "origin": "engine",
    "engine_version": "0.5.0",
    "bundle_version": "audit-synthetic",
}
_DROP = object()


def _step(from_schema: int, to_schema: int) -> dict[str, object]:
    return {
        "from_schema": from_schema,
        "to_schema": to_schema,
        "engine_version": "0.5.1",
    }


def _text(**changes: object) -> str:
    stored = StoredState(PeriodState.zero(), _PRODUCER, ())
    payload = json.loads(stored_state_to_json(stored))
    payload.update(changes)
    return json.dumps({k: v for k, v in payload.items() if v is not _DROP})


_legacy = partial(
    _text,
    producer=_DROP,
    migrations=_DROP,
    engine_version="0.5.1",
    bundle_version="x",
)


def test_the_migration_applied_on_reading_follows_the_recorded_ones() -> None:
    """An earlier schema gains one record, under the running engine."""
    text = _text(
        schema_version=_CURRENT - 1,
        migrations=[_step(_CURRENT - 2, _CURRENT - 1)],
    )

    stored = stored_state_from_json(text)

    assert stored.producer == _PRODUCER
    assert stored.migrations == (
        SchemaMigration(_CURRENT - 2, _CURRENT - 1, "0.5.1"),
        SchemaMigration(_CURRENT - 1, _CURRENT, __version__),
    )


def test_the_recorded_migrations_are_written_and_read_back() -> None:
    """Each record keeps its two schemas and its engine version."""
    record = SchemaMigration(_CURRENT - 1, _CURRENT, "0.5.1")
    text = _text(migrations=[_step(_CURRENT - 1, _CURRENT)])

    assert stored_state_from_json(text).migrations == (record,)
