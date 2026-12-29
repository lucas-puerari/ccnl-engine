"""Bind a state to its producer before it is persisted.

The two ways a state comes to exist each have their constructor of
:class:`~italian_payroll_engine.balance.persistence.models.StoredState`: the closing
state of a result carries the repository that result read, and a state
imported from another provider's totals carries no repository.  Neither
asks the caller for a version, so a state is never stored under the
running engine's or the installed bundle's versions by mistake.
"""

from __future__ import annotations

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence.models import (
    StateOrigin,
    StateProducer,
    StoredState,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.validators import require_instance
from italian_payroll_engine.version import __version__ as engine_version
from italian_payroll_engine.year.results import PaymentsResult

__all__ = ["stored_closing_state", "stored_imported_state"]

_FEATURE = "period_state"


def stored_closing_state(result: PeriodResult | PaymentsResult) -> StoredState:
    """Return the closing state of ``result``, bound to the run that produced it.

    The producer is this engine and the knowledge repository the result
    read (``result.bundle_version``): with an injected repository, its
    version, not the one of the installed bundle.  A year result stores the
    state its last run closes with; a year result that ran no payment (the
    plan was repeated on the state its last payment closed with) produced
    no state, and keeps the :class:`StoredState` it was opened from, with
    its producer.

    Args:
        result: A result of :class:`~italian_payroll_engine.PayrollEngine`.

    Returns:
        The state to persist with
        :func:`~italian_payroll_engine.balance.persistence.serializers.stored_state_to_json`.

    Raises:
        InvalidInputError: When ``result`` is not a result, names no
            knowledge repository (it was not computed by
            :class:`~italian_payroll_engine.PayrollEngine`), or is a year result that
            ran no payment.
    """
    require_instance(result, (PeriodResult, PaymentsResult), "result", feature=_FEATURE)
    if result.bundle_version is None:
        msg = (
            "the result names no knowledge repository: store the closing state "
            "of a result computed by PayrollEngine"
        )
        raise InvalidInputError(msg, field="result.bundle_version", feature=_FEATURE)
    if isinstance(result, PaymentsResult) and not result.period_results:
        msg = (
            "the result ran no payment, so it produced no state: keep the "
            "stored state the plan was opened from, with its producer"
        )
        raise InvalidInputError(msg, field="result.period_results", feature=_FEATURE)
    producer = StateProducer(StateOrigin.ENGINE, engine_version, result.bundle_version)
    return StoredState(result.closing_state, producer, ())


def stored_imported_state(state: PeriodState) -> StoredState:
    """Return ``state``, imported from another provider, ready to persist.

    ``state`` is the one
    :meth:`~italian_payroll_engine.PayrollEngine.import_opening_balances` returned:
    its producer is this engine, which built it from the other provider's
    totals, with no knowledge repository.

    Args:
        state: The state built from the imported totals.

    A ``state`` that is not a
    :class:`~italian_payroll_engine.balance.models.PeriodState`
    raises :class:`~italian_payroll_engine.errors.InvalidInputError`.

    Returns:
        The state to persist with
        :func:`~italian_payroll_engine.balance.persistence.serializers.stored_state_to_json`.
    """
    require_instance(state, PeriodState, "state", feature=_FEATURE)
    producer = StateProducer(StateOrigin.OPENING_BALANCES, engine_version, None)
    return StoredState(state, producer, ())
