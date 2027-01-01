"""What a tax year plan refuses, and the entry it names."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.mutation.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

_Y2026 = year(commercio_l4())
_Y2027 = replace(
    _Y2026,
    year=2027,
    current_year=CurrentYearTaxFacts.employment_only(2027, date(2025, 1, 1)),
)
_OPENED = replace(_Y2026, opening_state=PeriodState.zero())
_NEXT_FACTS = CurrentYearTaxFacts.employment_only(2027, date(2025, 1, 1))


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(TaxYearPlan, 2026, ()),
            "a tax year plan needs at least one competence year",
            "TaxYearPlan.competence_years",
        ),
        (
            partial(TaxYearPlan, 2027, (_Y2026, _Y2026)),
            ("competence year 2026 must appear once and not after the tax year 2027"),
            "TaxYearPlan.competence_years[1]",
        ),
        (
            partial(TaxYearPlan, 2026, (_Y2027,)),
            ("competence year 2027 must appear once and not after the tax year 2026"),
            "TaxYearPlan.competence_years[0]",
        ),
        (
            partial(TaxYearPlan, 2026, (_OPENED,)),
            (
                "a competence year of a tax year plan carries no opening state: "
                "set TaxYearPlan.opening_state instead"
            ),
            "TaxYearPlan.competence_years[0].opening_state",
        ),
        (
            partial(TaxYearPlan, 2026, (_Y2026,), current_year=_NEXT_FACTS),
            "current_year is of tax year 2027, not 2026",
            "TaxYearPlan.current_year",
        ),
    ],
)
def test_a_plan_that_cannot_make_a_tax_year_is_refused(
    build: Callable[[], object], message: str, field: str
) -> None:
    """The error names the entry of the plan and why it does not fit."""
    assert_refused(build, message, field, "tax_year_plan")


def test_the_year_before_and_the_tax_year_itself_are_accepted() -> None:
    """Facts of the tax year go with the competence years up to it."""
    plan = TaxYearPlan(2027, (_Y2026, _Y2027), current_year=_NEXT_FACTS)

    assert plan.competence_years == (_Y2026, _Y2027)
