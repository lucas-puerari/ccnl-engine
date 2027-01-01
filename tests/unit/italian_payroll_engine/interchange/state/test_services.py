"""Tests for binding a result's closing state to its producer."""

from typing import TYPE_CHECKING, cast

import pytest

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

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def test_invalid_result_identifies_the_field_and_feature() -> None:
    """A rejected result reports the input field and state feature."""
    with pytest.raises(InvalidInputError) as exc:
        stored_closing_state(cast("PeriodResult", object()))

    assert exc.value.field == "result"
    assert exc.value.feature == "period_state"


def test_an_imported_state_has_this_engine_and_no_repository() -> None:
    """Built from another provider's totals: no knowledge was read."""
    state = PeriodState.zero()

    assert stored_imported_state(state) == StoredState(
        state,
        StateProducer(StateOrigin.OPENING_BALANCES, engine_version, None),
        (),
    )


def test_only_a_state_can_be_stored_as_imported() -> None:
    """Anything else is refused under the argument's name."""
    with pytest.raises(InvalidInputError, match="state must be a PeriodState") as exc:
        stored_imported_state(cast("PeriodState", object()))

    assert (exc.value.field, exc.value.feature) == ("state", "period_state")
