"""Tests for binding a result's closing state to its producer."""

from dataclasses import replace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PayrollEngine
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
from tests.knowledge.italian_payroll_engine.period.builders import competence_year

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def test_year_with_payments_stores_its_last_closing_state() -> None:
    """A year that ran payments produces a state that can be stored."""
    year = PayrollEngine().calculate_competence_year(competence_year())
    assert year.period_results

    stored = stored_closing_state(year)

    assert stored.state == year.period_results[-1].closing_state
    assert stored.producer.bundle_version == year.bundle_version


def test_invalid_result_identifies_the_field_and_feature() -> None:
    """A rejected result reports the input field and state feature."""
    with pytest.raises(InvalidInputError) as exc:
        stored_closing_state(cast("PeriodResult", object()))

    assert exc.value.field == "result"
    assert exc.value.feature == "period_state"


@pytest.mark.parametrize(
    ("change", "field", "message"),
    [
        (
            {"bundle_version": None},
            "result.bundle_version",
            (
                "the result names no knowledge repository: store the closing state "
                "of a result computed by PayrollEngine"
            ),
        ),
        (
            {"period_results": ()},
            "result.period_results",
            (
                "the result ran no payment, so it produced no state: keep the "
                "stored state the plan was opened from, with its producer"
            ),
        ),
    ],
    ids=["no-repository", "no-payment"],
)
def test_a_result_without_a_producible_state_is_refused(
    change: dict[str, object], field: str, message: str
) -> None:
    """A state is never stored under a version the run did not read."""
    year = PayrollEngine().calculate_competence_year(competence_year())

    with pytest.raises(InvalidInputError) as raised:
        stored_closing_state(replace(year, **change))  # type: ignore[arg-type]

    assert (raised.value.field, raised.value.feature) == (field, "period_state")
    assert message in str(raised.value)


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
