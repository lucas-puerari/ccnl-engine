"""Persistence provenance and schema migration invariants."""

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence.models import (
    SchemaMigration,
    StateOrigin,
    StateProducer,
    StoredState,
)
from italian_payroll_engine.errors import InvalidInputError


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


def test_stored_state_accepts_chained_migrations() -> None:
    """Adjacent migrations meet and the last reaches the current schema."""
    current = PeriodState.SCHEMA_VERSION
    chain = (
        SchemaMigration(current - 2, current - 1, "v"),
        SchemaMigration(current - 1, current, "v"),
    )
    producer = StateProducer(StateOrigin.ENGINE, "v", "b")
    assert StoredState(PeriodState.zero(), producer, chain).migrations == chain


def test_stored_state_rejects_invalid_migration_item() -> None:
    """The error identifies the invalid migration and its feature."""
    producer = StateProducer(StateOrigin.ENGINE, "v", "b")
    with pytest.raises(InvalidInputError) as exc:
        StoredState(PeriodState.zero(), producer, (1,))  # type: ignore[arg-type]
    assert exc.value.field == "StoredState.migrations[0]"
    assert exc.value.feature == "period_state"


def test_stored_state_rejects_gap() -> None:
    """A migration must start at the preceding destination."""
    current = PeriodState.SCHEMA_VERSION
    chain = (
        SchemaMigration(current - 3, current - 2, "v"),
        SchemaMigration(current - 1, current, "v"),
    )
    producer = StateProducer(StateOrigin.ENGINE, "v", "b")
    with pytest.raises(ValueError, match=r".+") as exc:
        StoredState(PeriodState.zero(), producer, chain)
    assert (
        str(exc.value) == f"migration from schema {current - 1} does not follow "
        f"the one to schema {current - 2}"
    )


def test_stored_state_rejects_chain_ending_before_current_schema() -> None:
    """The final destination must be the current schema."""
    current = PeriodState.SCHEMA_VERSION
    chain = (SchemaMigration(current - 2, current - 1, "v"),)
    producer = StateProducer(StateOrigin.ENGINE, "v", "b")
    with pytest.raises(ValueError, match=r".+") as exc:
        StoredState(PeriodState.zero(), producer, chain)
    assert (
        str(exc.value) == f"the last migration ends at schema {current - 1}, "
        f"not at the current {current}"
    )
