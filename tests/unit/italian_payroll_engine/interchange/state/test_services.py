"""Tests for binding a result's closing state to its producer."""

from dataclasses import replace
from functools import partial
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence.models import (
    StateOrigin,
    StateProducer,
    StoredState,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.interchange.state.services import (
    stored_closing_state,
    stored_imported_state,
)
from italian_payroll_engine.version import __version__ as engine_version
from italian_payroll_engine.year.results import PaymentsResult
from tests.unit.italian_payroll_engine.reconciliation.builders import ResultBuilder

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


@pytest.mark.parametrize(
    ("case", "field", "words"),
    [
        ("type", "result", "result must be"),
        ("no_producer", "result.bundle_version", "names no knowledge repository"),
        (
            "no_payment",
            "result.period_results",
            "ran no payment, so it produced no state",
        ),
        ("not_state", "state", "state must be a PeriodState"),
    ],
)
def test_only_a_produced_or_imported_state_can_be_stored(
    case: str, field: str, words: str
) -> None:
    """Reject wrong types, an unversioned result and a year that produced nothing."""
    result: PeriodResult | PaymentsResult
    if case == "no_producer":
        result = ResultBuilder().build()
    elif case == "no_payment":
        result = PaymentsResult(
            (),
            PeriodState.zero(),
            mode=EngineMode.SIMULATION,
            bundle_version="provider-v2",
        )
    else:
        result = cast("PeriodResult", object())
    store = (
        partial(stored_imported_state, cast("PeriodState", object()))
        if case == "not_state"
        else partial(stored_closing_state, result)
    )
    with pytest.raises(InvalidInputError, match=words) as exc:
        store()
    assert (exc.value.field, exc.value.feature) == (field, "period_state")


def test_an_imported_state_has_this_engine_and_no_repository() -> None:
    """Built from another provider's totals: no knowledge was read."""
    state = PeriodState.zero()

    assert stored_imported_state(state) == StoredState(
        state,
        StateProducer(StateOrigin.OPENING_BALANCES, engine_version, None),
        (),
    )


@pytest.mark.parametrize("annual", [False, True])
def test_produced_state_keeps_its_repository_and_not_the_opening(
    *, annual: bool
) -> None:
    """Both result shapes store the closing state with the supplying bundle."""
    period = replace(ResultBuilder().build(), bundle_version="provider-v2")
    result = (
        PaymentsResult(
            (period,),
            PeriodState.zero(),
            mode=EngineMode.SIMULATION,
            bundle_version="provider-v2",
        )
        if annual
        else period
    )
    stored = stored_closing_state(result)
    assert stored.state is period.closing_state
    assert stored.producer == StateProducer(
        StateOrigin.ENGINE, engine_version, "provider-v2"
    )
    assert stored.migrations == ()
