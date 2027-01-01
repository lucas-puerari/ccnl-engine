"""A stored state, its producer and its migrations hold their invariants."""

from __future__ import annotations

from typing import Any

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence.models import (
    SchemaMigration,
    StateOrigin,
    StateProducer,
    StoredState,
)
from italian_payroll_engine.errors import InvalidInputError

_CURRENT = PeriodState.SCHEMA_VERSION
_ENGINE = StateProducer(StateOrigin.ENGINE, "1.0.0", "2026.1")


@pytest.mark.parametrize(
    ("origin", "bundle"),
    [
        pytest.param(StateOrigin.ENGINE, "2026.1", id="engine"),
        pytest.param(StateOrigin.OPENING_BALANCES, None, id="imported"),
    ],
)
def test_a_producer_holds_the_versions_its_origin_reads(
    origin: StateOrigin, bundle: str | None
) -> None:
    """A computed state names its repository; an imported one names none."""
    producer = StateProducer(origin, "1.0.0", bundle)

    assert (producer.origin, producer.engine_version, producer.bundle_version) == (
        origin,
        "1.0.0",
        bundle,
    )


@pytest.mark.parametrize(
    ("args", "match"),
    [
        pytest.param((StateOrigin.ENGINE, "", "2026.1"), "engine_version", id="empty"),
        pytest.param((StateOrigin.ENGINE, " ", "2026.1"), "engine_version", id="blank"),
        pytest.param((StateOrigin.ENGINE, 1, "2026.1"), "engine_version", id="int"),
        pytest.param((StateOrigin.ENGINE, "1.0.0", None), "bundle_version", id="none"),
        pytest.param((StateOrigin.ENGINE, "1.0.0", ""), "bundle_version", id="empty-b"),
        pytest.param(
            (StateOrigin.OPENING_BALANCES, "1.0.0", "2026.1"),
            "imported opening balances must be None",
            id="imported-bundle",
        ),
    ],
)
def test_a_producer_with_a_wrong_version_is_rejected(
    args: tuple[Any, ...], match: str
) -> None:
    """Each version is a non-empty string, the bundle only for a computed state."""
    with pytest.raises(ValueError, match=match):
        StateProducer(*args)


def test_a_producer_origin_is_a_state_origin() -> None:
    """A bare string is not an origin."""
    with pytest.raises(InvalidInputError, match=r"StateProducer\.origin") as exc:
        StateProducer("engine", "1.0.0", "2026.1")  # type: ignore[arg-type]
    assert exc.value.feature == "period_state"


@pytest.mark.parametrize(
    ("args", "match"),
    [
        pytest.param(("14", 15, "1.0.0"), "from_schema", id="from-text"),
        pytest.param((14, True, "1.0.0"), "to_schema", id="to-bool"),
        pytest.param((15, 15, "1.0.0"), "must follow", id="same"),
        pytest.param((15, 14, "1.0.0"), "must follow", id="backwards"),
        pytest.param((14, 15, ""), "engine_version", id="no-engine"),
    ],
)
def test_a_malformed_migration_is_rejected(args: tuple[Any, ...], match: str) -> None:
    """A migration goes forward between integer schemas, under a named engine."""
    with pytest.raises(ValueError, match=match):
        SchemaMigration(*args)


def test_a_stored_state_chains_its_migrations_up_to_the_current_schema() -> None:
    """Each step starts where the one before ends; the last ends at the current."""
    chain = (
        SchemaMigration(_CURRENT - 2, _CURRENT - 1, "0.9.0"),
        SchemaMigration(_CURRENT - 1, _CURRENT, "1.0.0"),
    )

    assert StoredState(PeriodState.zero(), _ENGINE, chain).migrations == chain
    assert StoredState(PeriodState.zero(), _ENGINE, ()).migrations == ()


@pytest.mark.parametrize(
    ("migrations", "message"),
    [
        pytest.param(
            (
                SchemaMigration(_CURRENT - 3, _CURRENT - 2, "0.9.0"),
                SchemaMigration(_CURRENT - 1, _CURRENT, "1.0.0"),
            ),
            f"migration from schema {_CURRENT - 1} does not follow "
            f"the one to schema {_CURRENT - 2}",
            id="gap",
        ),
        pytest.param(
            (SchemaMigration(_CURRENT - 2, _CURRENT - 1, "1.0.0"),),
            f"the last migration ends at schema {_CURRENT - 1}, "
            f"not at the current {_CURRENT}",
            id="short",
        ),
    ],
)
def test_a_broken_chain_of_migrations_is_rejected(
    migrations: tuple[SchemaMigration, ...], message: str
) -> None:
    """A gap or a chain short of the current schema is not a stored state."""
    with pytest.raises(ValueError, match=r".+") as refused:
        StoredState(PeriodState.zero(), _ENGINE, migrations)

    assert str(refused.value) == message


@pytest.mark.parametrize(
    ("args", "match"),
    [
        pytest.param((None, _ENGINE, ()), r"StoredState\.state", id="state"),
        pytest.param(
            (PeriodState.zero(), None, ()), r"StoredState\.producer", id="producer"
        ),
        pytest.param(
            (PeriodState.zero(), _ENGINE, []), r"StoredState\.migrations", id="list"
        ),
        pytest.param(
            (PeriodState.zero(), _ENGINE, (1,)),
            r"StoredState\.migrations\[0\]",
            id="item",
        ),
    ],
)
def test_a_stored_state_of_wrong_types_is_rejected(
    args: tuple[Any, ...], match: str
) -> None:
    """Each field is of its type."""
    with pytest.raises(InvalidInputError, match=match) as refused:
        StoredState(*args)

    assert refused.value.feature == "period_state"


def test_imported_producer_has_no_bundle() -> None:
    """An imported state did not read a repository."""
    producer = StateProducer(StateOrigin.OPENING_BALANCES, "1", None)
    assert producer.bundle_version is None


def test_imported_producer_rejects_bundle() -> None:
    """A repository version is incompatible with an imported state."""
    with pytest.raises(
        ValueError,
        match=r"^bundle_version of imported opening balances must be None; got 'v'$",
    ):
        StateProducer(StateOrigin.OPENING_BALANCES, "1", "v")


def test_migration_accepts_forward_integer_schemas() -> None:
    """A migration records a strictly forward step and its engine."""
    migration = SchemaMigration(1, 2, "v")
    assert (migration.from_schema, migration.to_schema, migration.engine_version) == (
        1,
        2,
        "v",
    )


@pytest.mark.parametrize(
    ("start", "end", "message"),
    [
        ("1", 2, "from_schema must be an integer; got '1'"),
        (1, True, "to_schema must be an integer; got True"),
        (1, 1, "to_schema 1 must follow from_schema 1"),
    ],
)
def test_migration_rejects_invalid_schemas(
    start: int | str, end: int | str, message: str
) -> None:
    """Both schemas are integers and the destination must follow the source."""
    with pytest.raises(ValueError, match=r".+") as exc:
        SchemaMigration(start, end, "v")  # type: ignore[arg-type]
    assert str(exc.value) == message


def test_migration_rejects_blank_engine_version() -> None:
    """A migration identifies its engine by a non-blank version."""
    with pytest.raises(ValueError, match=r".+") as exc:
        SchemaMigration(1, 2, " ")
    assert (
        str(exc.value) == "engine_version must be a non-empty version string; got ' '"
    )
