"""Tests for binding a result's closing state to its producer."""

from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.interchange.state.services import stored_closing_state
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
