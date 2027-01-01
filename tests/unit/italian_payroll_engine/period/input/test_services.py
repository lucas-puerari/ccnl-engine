"""Validation of the engine mode and of the arguments of the facade."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.input.services import (
    closing_state,
    competence_plan,
    next_tax_year,
    opening_balances,
    parse_mode,
    period_request,
    tax_year_plan,
)
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from tests.knowledge.italian_payroll_engine.balance.builders import unpaid_months_before
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from collections.abc import Callable


@pytest.mark.parametrize("mode", list(EngineMode))
def test_member_and_value_name_the_same_mode(mode: EngineMode) -> None:
    """A member or its string value both resolve."""
    assert parse_mode(mode) is mode
    assert parse_mode(mode.value) is mode


def test_unknown_mode_is_invalid_input() -> None:
    """A typo is a typed public error, not a bare ValueError."""
    with pytest.raises(InvalidInputError, match="'production'") as exc_info:
        parse_mode("production")

    assert "'simulation', 'operational'" in str(exc_info.value.remediation)


@pytest.mark.parametrize(
    ("check", "field"),
    [
        (period_request, "request"),
        (competence_plan, "plan"),
        (tax_year_plan, "plan"),
        (opening_balances, "balances"),
        (closing_state, "closing_state"),
    ],
)
@pytest.mark.parametrize("value", [None, {}, "2026-01-regular", object()])
def test_facade_arguments_of_the_wrong_type_are_invalid_input(
    check: Callable[[object], object], field: str, value: object
) -> None:
    """A dict, a string or ``None`` never reaches the calculation."""
    with pytest.raises(InvalidInputError) as raised:
        check(value)

    assert raised.value.field == field
    assert raised.value.feature == "payroll_engine"


def test_a_period_state_passes_as_closing_state() -> None:
    """The closing state is returned unchanged."""
    state = PeriodState.zero()
    assert closing_state(state) is state


@pytest.mark.parametrize(
    ("check", "field", "expected"),
    [
        (period_request, "request", "a PeriodInput"),
        (competence_plan, "plan", "a CompetenceYearPlan"),
        (opening_balances, "balances", "OpeningBalances"),
        (tax_year_plan, "plan", "a TaxYearPlan"),
        (closing_state, "closing_state", "a PeriodState"),
    ],
    ids=["period", "competence", "balances", "tax-year", "state"],
)
def test_a_value_of_another_type_is_refused_by_name(
    check: Callable[[object], object], field: str, expected: str
) -> None:
    """The error names the argument, what it must be and what came."""
    with pytest.raises(InvalidInputError) as raised:
        check("not-it")

    assert (raised.value.field, raised.value.feature) == (field, "payroll_engine")
    assert f"{field} must be {expected}; got 'not-it'" in str(raised.value)
    assert raised.value.remediation == f"Supply {field} as {expected}."


def test_a_tax_year_plan_is_returned_as_it_came() -> None:
    """A plan of the right type passes."""
    competence = year(commercio_l4())
    assert isinstance(competence, CompetenceYearPlan)
    plan = TaxYearPlan(2026, (competence,))

    assert tax_year_plan(plan) is plan


def test_year_end_input_binds_the_next_cash_year_without_reopening_runs() -> None:
    """The last payment settled its tax year; its competence records remain closed."""
    state = unpaid_months_before(2, day=28)
    settled = replace(
        state, cash=replace(state.cash, conguaglio=state.cash.payments[-1])
    )
    advanced = next_tax_year(settled)
    assert advanced.cash == TaxCashState(
        tax_year=2027, obligations=settled.cash.obligations
    )
    assert advanced.accrual == settled.accrual
