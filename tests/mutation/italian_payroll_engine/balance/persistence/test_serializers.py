"""Reading the envelope of a stored state: what it keeps, adds and refuses."""

from __future__ import annotations

import json
from functools import partial

import pytest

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
from tests.mutation.italian_payroll_engine.refusals import assert_refused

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


def test_a_text_of_the_first_envelope_was_produced_by_the_engine() -> None:
    """The versions at the top are those of the producer."""
    stored = stored_state_from_json(_legacy())

    assert stored == StoredState(
        PeriodState.zero(), StateProducer(StateOrigin.ENGINE, "0.5.1", "x"), ()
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


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        (
            _legacy(note="n"),
            (
                "the envelope has keys ['bundle_version', 'engine_version', 'note'], "
                "expected ['bundle_version', 'engine_version']"
            ),
        ),
        (_text(producer=[]), "the producer [] is not an object"),
        (
            _text(producer={**_PRODUCER_JSON, "origin": "other"}),
            "the producer origin 'other' is not known",
        ),
        (_text(migrations={}), "the migrations {} are not a list"),
        (_text(migrations=[1]), "a migration 1 is not an object"),
        (
            _text(migrations=[{}]),
            (
                "a migration has keys [], expected "
                "['engine_version', 'from_schema', 'to_schema']"
            ),
        ),
        (
            _text(migrations=[{**_step(1, 2), "to_schema": "2"}]),
            "to_schema must be an integer; got '2'",
        ),
        (
            _text(
                schema_version=_CURRENT,
                migrations=[_step(27, 28), _step(28, 29), _step(29, 30)],
            ),
            (
                f"the last migration ends at schema 30, not at the schema {_CURRENT} "
                "of the text"
            ),
        ),
    ],
)
def test_a_malformed_envelope_says_what_is_wrong(text: str, reason: str) -> None:
    """The whole text is rejected, with the reason and no field."""
    assert_refused(
        partial(stored_state_from_json, text),
        f"cannot read the persisted state: {reason}",
        None,
        "period_state",
    )


def test_the_recorded_migrations_are_written_and_read_back() -> None:
    """Each record keeps its two schemas and its engine version."""
    record = SchemaMigration(_CURRENT - 1, _CURRENT, "0.5.1")
    text = _text(migrations=[_step(_CURRENT - 1, _CURRENT)])

    assert stored_state_from_json(text).migrations == (record,)
