(
    """A persisted :class:`~italian_payroll_engine.balance.models.PeriodState`"""
    """ and its provenance.

A state is stored with who produced it: the engine and the knowledge
repository of the run that closed it, or the import of another provider's
totals.  The producer is fixed when the state is first stored and never
rewritten: a later engine that reads the state and stores it again keeps
it, and records a schema migration it applied as a separate step.
"""
)

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import final

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.validators import require_instance

__all__ = ["SchemaMigration", "StateOrigin", "StateProducer", "StoredState"]

_FEATURE = "period_state"


class StateOrigin(StrEnum):
    """How the producer built a stored state.

    Attributes:
        ENGINE: The closing state of a run the engine computed with the
            rules of a knowledge repository.
        OPENING_BALANCES: The state the engine built from another
            provider's totals (``OpeningBalances``); no rule was read.
    """

    ENGINE = "engine"
    OPENING_BALANCES = "opening_balances"


def _check_version(name: str, value: object) -> None:
    if not isinstance(value, str) or not value.strip():
        msg = f"{name} must be a non-empty version string; got {value!r}"
        raise ValueError(msg)


@final
@dataclass(frozen=True)
class StateProducer:
    """The engine, and the repository when one was read, that produced a state.

    Attributes:
        origin: How the state was built.
        engine_version: Version of the engine that built it.
        bundle_version: Version of the knowledge repository the run read
            (``PeriodResult.bundle_version``): a string for
            :attr:`StateOrigin.ENGINE`, ``None`` for
            :attr:`StateOrigin.OPENING_BALANCES`, which reads no rule.
    """

    origin: StateOrigin
    engine_version: str
    bundle_version: str | None

    def __post_init__(self) -> None:
        """Validate the versions against the origin.

        An ``origin`` that is not a :class:`StateOrigin` raises
        :class:`~italian_payroll_engine.errors.InvalidInputError`.

        Raises:
            ValueError: When a version is not a non-empty string, or
                ``bundle_version`` does not match ``origin``.
        """
        require_instance(
            self.origin, StateOrigin, "StateProducer.origin", feature=_FEATURE
        )
        _check_version("engine_version", self.engine_version)
        if self.origin is StateOrigin.ENGINE:
            _check_version("bundle_version", self.bundle_version)
        elif self.bundle_version is not None:
            msg = (
                "bundle_version of imported opening balances must be None; "
                f"got {self.bundle_version!r}"
            )
            raise ValueError(msg)


@final
@dataclass(frozen=True)
class SchemaMigration:
    """A schema migration an engine applied to a stored state when reading it.

    Attributes:
        from_schema: Schema version the state was stored with.
        to_schema: Schema version the engine brought it to.
        engine_version: Version of the engine that migrated it.
    """

    from_schema: int
    to_schema: int
    engine_version: str

    def __post_init__(self) -> None:
        """Validate the schemas and the version.

        Raises:
            ValueError: When a schema is not an integer, ``to_schema`` is
                not after ``from_schema``, or the version is not a
                non-empty string.
        """
        for name in ("from_schema", "to_schema"):
            if type(getattr(self, name)) is not int:
                msg = f"{name} must be an integer; got {getattr(self, name)!r}"
                raise ValueError(msg)
        if self.to_schema <= self.from_schema:
            msg = (
                f"to_schema {self.to_schema} must follow from_schema {self.from_schema}"
            )
            raise ValueError(msg)
        _check_version("engine_version", self.engine_version)


@final
@dataclass(frozen=True)
class StoredState:
    """A state as it is persisted: the state, its producer and its migrations.

    Attributes:
        state: The state, of the current schema.
        producer: Who produced the state; kept as it is on every read and
            store.
        migrations: The schema migrations applied since the state was first
            stored, oldest first, each starting where the one before ends
            and the last ending at the current schema.

    Raises:
        TypeError: When a field is not of its type.
        ValueError: When the migrations do not chain up to the current
            schema.
    """

    state: PeriodState
    producer: StateProducer
    migrations: tuple[SchemaMigration, ...]

    def __post_init__(self) -> None:
        """Validate the types and the chain of migrations.

        A field that is not of its type raises
        :class:`~italian_payroll_engine.errors.InvalidInputError` with its path.

        Raises:
            ValueError: When the migrations do not chain up to the current
                schema.
        """
        require_instance(self.state, PeriodState, "StoredState.state", feature=_FEATURE)
        require_instance(
            self.producer, StateProducer, "StoredState.producer", feature=_FEATURE
        )
        require_instance(
            self.migrations, tuple, "StoredState.migrations", feature=_FEATURE
        )
        for i, migration in enumerate(self.migrations):
            require_instance(
                migration,
                SchemaMigration,
                f"StoredState.migrations[{i}]",
                feature=_FEATURE,
            )
        for before, after in zip(self.migrations, self.migrations[1:], strict=False):
            if after.from_schema != before.to_schema:
                msg = (
                    f"migration from schema {after.from_schema} does not follow "
                    f"the one to schema {before.to_schema}"
                )
                raise ValueError(msg)
        if self.migrations and self.migrations[-1].to_schema != (
            PeriodState.SCHEMA_VERSION
        ):
            msg = (
                f"the last migration ends at schema {self.migrations[-1].to_schema}, "
                f"not at the current {PeriodState.SCHEMA_VERSION}"
            )
            raise ValueError(msg)
