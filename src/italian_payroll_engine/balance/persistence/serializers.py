(
    """Persist a :class:`~italian_payroll_engine.balance.persistence.models."""
    """StoredState` as JSON.

The public pair of the domain codec.  The text carries the state, its
schema version, the producer of the state and the schema migrations it went
through:

.. code-block:: json

    {"schema_version": 30,
     "producer": {"origin": "engine", "engine_version": "0.1.0",
                  "bundle_version": "2026.3+94570a26348a"},
     "migrations": [],
     "state": {"$type": "PeriodState", "...": "..."}}

Writing never stamps the running engine or the installed bundle: the
producer is the one the stored state names.  Reading keeps it and, when
the text is of an earlier schema, appends the migration this engine
applied.  A text of the first envelope, with ``engine_version`` and
``bundle_version`` at the top and no producer, is read as a state the
engine produced with those versions.
"""
)

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from italian_payroll_engine.balance import serializers as state_codec
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence.models import (
    SchemaMigration,
    StateOrigin,
    StateProducer,
    StoredState,
)
from italian_payroll_engine.version import __version__ as engine_version

__all__ = ["stored_state_from_json", "stored_state_to_json"]

_PRODUCER_KEYS = frozenset({"origin", "engine_version", "bundle_version"})
_MIGRATION_KEYS = frozenset({"from_schema", "to_schema", "engine_version"})
_LEGACY_KEYS = frozenset({"engine_version", "bundle_version"})


def stored_state_to_json(stored: StoredState) -> str:
    """Return ``stored`` as JSON text, with its producer and migrations as they are.

    Returns:
        The JSON text of the stored state.
    """
    producer = stored.producer
    envelope = {
        "producer": {
            "origin": producer.origin.value,
            "engine_version": producer.engine_version,
            "bundle_version": producer.bundle_version,
        },
        "migrations": [
            {
                "from_schema": m.from_schema,
                "to_schema": m.to_schema,
                "engine_version": m.engine_version,
            }
            for m in stored.migrations
        ],
    }
    return state_codec.period_state_to_json(stored.state, envelope=envelope)


def stored_state_from_json(text: str) -> StoredState:
    """Return the stored state written by :func:`stored_state_to_json`.

    A state written by another engine or knowledge repository reads back
    with that producer.  A state of an earlier schema is migrated to the
    current one, and the migration is appended to its migrations under this
    engine's version.  A text that is not such JSON, of a schema newer than
    this engine or older than the first release's schema, whose producer or
    migrations are malformed, or that names a type outside the persisted
    state raises :class:`~italian_payroll_engine.errors.InvalidInputError`: recompute
    the runs, or import the balances with
    :class:`~italian_payroll_engine.balance.opening.provider.services.OpeningBalances`.

    Returns:
        The stored state, its invariants checked by its constructors.
    """
    decoded = state_codec.period_state_from_json(text)
    envelope = decoded.envelope
    if "producer" in envelope:
        _object(envelope, frozenset({"producer", "migrations"}), "the envelope")
        producer = _producer(envelope["producer"])
        migrations = _migrations(envelope["migrations"])
    else:
        _object(envelope, _LEGACY_KEYS, "the envelope")
        producer = _producer({"origin": StateOrigin.ENGINE.value, **envelope})
        migrations = ()
    if migrations and migrations[-1].to_schema != decoded.schema_version:
        state_codec.reject_state(
            f"the last migration ends at schema {migrations[-1].to_schema}, "
            f"not at the schema {decoded.schema_version} of the text"
        )
    if decoded.schema_version < PeriodState.SCHEMA_VERSION:
        migrations = (
            *migrations,
            SchemaMigration(
                decoded.schema_version, PeriodState.SCHEMA_VERSION, engine_version
            ),
        )
    return _built(lambda: StoredState(decoded.state, producer, migrations))


def _object(found: object, expected: frozenset[str], what: str) -> dict[str, Any]:
    if not isinstance(found, dict):
        state_codec.reject_state(f"{what} {found!r} is not an object")
    if set(found) != expected:
        state_codec.reject_state(
            f"{what} has keys {sorted(found)}, expected {sorted(expected)}"
        )
    return found


def _producer(found: object) -> StateProducer:
    fields = _object(found, _PRODUCER_KEYS, "the producer")
    origin = fields["origin"]
    if not isinstance(origin, str) or origin not in {o.value for o in StateOrigin}:
        state_codec.reject_state(f"the producer origin {origin!r} is not known")
    return _built(
        lambda: StateProducer(
            StateOrigin(origin), fields["engine_version"], fields["bundle_version"]
        )
    )


def _migrations(found: object) -> tuple[SchemaMigration, ...]:
    if not isinstance(found, list):
        state_codec.reject_state(f"the migrations {found!r} are not a list")
    return tuple(_migration(item) for item in found)


def _migration(found: object) -> SchemaMigration:
    fields = _object(found, _MIGRATION_KEYS, "a migration")
    return _built(
        lambda: SchemaMigration(
            fields["from_schema"], fields["to_schema"], fields["engine_version"]
        )
    )


def _built[T](build: Callable[[], T]) -> T:
    try:
        return build()
    except (TypeError, ValueError) as exc:
        state_codec.reject_state(str(exc))
