"""Tests for the checks on what a caller passes to the facade."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.input.services import (
    closing_state,
    competence_plan,
    opening_balances,
    period_request,
    tax_year_plan,
)
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from collections.abc import Callable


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
