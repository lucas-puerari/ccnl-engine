"""Public persistence of a stored state: its producer is written and kept as given."""

from __future__ import annotations

import json
from typing import Any

import pytest

from italian_payroll_engine.balance import serializers as state_codec
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence import serializers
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
from italian_payroll_engine.balance.serializers import DecodedState
from italian_payroll_engine.errors import InvalidInputError

_CURRENT = PeriodState.SCHEMA_VERSION
_PRODUCER = StateProducer(StateOrigin.ENGINE, "0.5.0", "audit-synthetic")
_IMPORTED = StateProducer(StateOrigin.OPENING_BALANCES, "0.5.0", None)
_MIGRATED = (SchemaMigration(_CURRENT - 1, _CURRENT, "0.5.1"),)


def _text(**changes: object) -> str:
    payload = json.loads(
        stored_state_to_json(StoredState(PeriodState.zero(), _PRODUCER, ()))
    )
    payload.update(changes)
    return json.dumps({k: v for k, v in payload.items() if v is not _DROP})


_DROP = object()


@pytest.mark.parametrize(
    "stored",
    [
        pytest.param(StoredState(PeriodState.zero(), _PRODUCER, ()), id="engine"),
        pytest.param(StoredState(PeriodState.zero(), _IMPORTED, ()), id="imported"),
        pytest.param(
            StoredState(PeriodState.zero(), _PRODUCER, _MIGRATED), id="migrated"
        ),
    ],
)
def test_a_stored_state_reads_back_equal_and_writes_back_identical(
    stored: StoredState,
) -> None:
    """Producer and migrations survive the round trip, the text byte for byte."""
    text = stored_state_to_json(stored)

    assert stored_state_from_json(text) == stored
    assert stored_state_to_json(stored_state_from_json(text)) == text


def test_the_text_names_the_producer_not_the_running_engine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Writing under another engine keeps the versions of the producer."""
    monkeypatch.setattr(serializers, "engine_version", "9.9.9")
    stored = StoredState(PeriodState.zero(), _PRODUCER, _MIGRATED)

    payload = json.loads(stored_state_to_json(stored))

    assert payload["producer"] == {
        "origin": "engine",
        "engine_version": "0.5.0",
        "bundle_version": "audit-synthetic",
    }
    assert payload["migrations"] == [
        {"from_schema": _CURRENT - 1, "to_schema": _CURRENT, "engine_version": "0.5.1"}
    ]
    assert payload["schema_version"] == _CURRENT


def test_a_text_of_the_first_envelope_is_a_state_of_the_engine() -> None:
    """Top-level engine and bundle versions are the producer of a computed state."""
    text = _text(
        producer=_DROP, migrations=_DROP, engine_version="0.5.1", bundle_version="x"
    )

    stored = stored_state_from_json(text)

    assert stored == StoredState(
        PeriodState.zero(), StateProducer(StateOrigin.ENGINE, "0.5.1", "x"), ()
    )


def _decoded_at(
    monkeypatch: pytest.MonkeyPatch, schema: int, envelope: dict[str, Any]
) -> None:
    decoded = DecodedState(PeriodState.zero(), schema, envelope)
    monkeypatch.setattr(state_codec, "period_state_from_json", lambda _text: decoded)


def test_a_migration_this_engine_applies_is_recorded_after_the_earlier_ones(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A text of an earlier schema gains one record, under the running engine."""
    monkeypatch.setattr(serializers, "engine_version", "9.9.9")
    earlier = {"from_schema": _CURRENT - 2, "to_schema": _CURRENT - 1}
    _decoded_at(
        monkeypatch,
        _CURRENT - 1,
        {
            "producer": json.loads(_text())["producer"],
            "migrations": [{**earlier, "engine_version": "0.5.1"}],
        },
    )

    stored = stored_state_from_json("ignored")

    assert stored.producer == _PRODUCER
    assert stored.migrations == (
        SchemaMigration(_CURRENT - 2, _CURRENT - 1, "0.5.1"),
        SchemaMigration(_CURRENT - 1, _CURRENT, "9.9.9"),
    )


def test_migrations_that_do_not_reach_the_schema_of_the_text_are_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The last recorded migration ends at the schema the text was written with."""
    _decoded_at(
        monkeypatch,
        _CURRENT - 1,
        {
            "producer": json.loads(_text())["producer"],
            "migrations": [
                {
                    "from_schema": _CURRENT - 3,
                    "to_schema": _CURRENT - 2,
                    "engine_version": "0.5.1",
                }
            ],
        },
    )

    with pytest.raises(InvalidInputError, match="not at the schema"):
        stored_state_from_json("ignored")


_PRODUCER_JSON = {
    "origin": "engine",
    "engine_version": "0.5.0",
    "bundle_version": "audit-synthetic",
}
_MIGRATION_JSON = {
    "from_schema": _CURRENT - 1,
    "to_schema": _CURRENT,
    "engine_version": "0.5.1",
}


@pytest.mark.parametrize(
    ("text", "match"),
    [
        pytest.param(_text(producer={}), "expected", id="producer-empty"),
        pytest.param(
            _text(producer={**_PRODUCER_JSON, "provider": "x"}),
            "expected",
            id="producer-extra-key",
        ),
        pytest.param(
            _text(producer={**_PRODUCER_JSON, "origin": []}),
            "is not known",
            id="origin-a-list",
        ),
        pytest.param(
            _text(producer={**_PRODUCER_JSON, "origin": {}}),
            "is not known",
            id="origin-an-object",
        ),
        pytest.param(
            _text(producer={**_PRODUCER_JSON, "engine_version": None}),
            "engine_version",
            id="no-engine",
        ),
        pytest.param(
            _text(producer={**_PRODUCER_JSON, "bundle_version": None}),
            "bundle_version",
            id="engine-without-bundle",
        ),
        pytest.param(
            _text(producer={**_PRODUCER_JSON, "origin": "opening_balances"}),
            "must be None",
            id="import-with-bundle",
        ),
        pytest.param(_text(migrations=_DROP), "expected", id="no-migrations"),
        pytest.param(
            _text(migrations=[{**_MIGRATION_JSON, "x": 1}]),
            "expected",
            id="migration-extra-key",
        ),
        pytest.param(
            _text(migrations=[{**_MIGRATION_JSON, "to_schema": "19"}]),
            "to_schema",
            id="migration-schema-text",
        ),
        pytest.param(
            _text(migrations=[{**_MIGRATION_JSON, "to_schema": _CURRENT - 1}]),
            "must follow",
            id="migration-backwards",
        ),
        pytest.param(
            _text(migrations=[{**_MIGRATION_JSON, "from_schema": _CURRENT - 2}] * 2),
            "does not follow",
            id="migrations-not-chained",
        ),
        pytest.param(_text(engine_version="0.5.1"), "expected", id="both-envelopes"),
        pytest.param(_text(note="x"), "expected", id="unknown-key"),
        pytest.param(
            _text(producer=_DROP, migrations=_DROP, engine_version="0.5.1"),
            "expected",
            id="first-envelope-without-bundle",
        ),
        pytest.param(
            _text(
                producer=_DROP,
                migrations=_DROP,
                engine_version=None,
                bundle_version="x",
            ),
            "engine_version",
            id="first-envelope-engine-not-text",
        ),
        pytest.param(
            _text(schema_version=_CURRENT + 1), "newer than", id="later-schema"
        ),
    ],
)
def test_a_malformed_envelope_is_invalid_input(text: str, match: str) -> None:
    """Every malformed producer or migration is an InvalidInputError, nothing else."""
    with pytest.raises(InvalidInputError, match=match):
        stored_state_from_json(text)


_GOLDEN = (
    '{"migrations": [{"engine_version": "0.6.0", "from_schema": %d, "to_schema": %d}], '
    '"producer": {"bundle_version": "audit-synthetic", "engine_version": "0.5.0", '
    '"origin": "engine"}, "schema_version": %d, "state": %s}'
)


def test_the_envelope_format_is_pinned() -> None:
    """A literal text reads as its stored state, which writes the same literal."""
    tree = json.dumps(json.loads(_text())["state"], sort_keys=True)
    text = _GOLDEN % (_CURRENT - 1, _CURRENT, _CURRENT, tree)
    stored = StoredState(
        PeriodState.zero(),
        _PRODUCER,
        (SchemaMigration(_CURRENT - 1, _CURRENT, "0.6.0"),),
    )

    assert stored_state_from_json(text) == stored
    assert stored_state_to_json(stored) == text


def _step(from_schema: int, to_schema: int) -> dict[str, object]:
    return {
        "from_schema": from_schema,
        "to_schema": to_schema,
        "engine_version": "0.5.1",
    }


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        (
            _text(
                producer=_DROP,
                migrations=_DROP,
                engine_version="0.5.1",
                bundle_version="x",
                note="n",
            ),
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
    with pytest.raises(InvalidInputError) as refused:
        stored_state_from_json(text)

    error = refused.value
    assert (str(error), error.field, error.feature) == (
        f"cannot read the persisted state: {reason}",
        None,
        "period_state",
    )
