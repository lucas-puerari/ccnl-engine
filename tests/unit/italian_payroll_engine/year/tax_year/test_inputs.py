"""Validation of a tax-year plan: its competence years and opening state."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.unit.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio", level_code="4", contract_type=Permanent()
)
_EMPLOYER = EmployerProfile(headcount=Headcount(50))


def _year(year: int, opening: PeriodState | None = None) -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=year,
        employment=_EMPLOYMENT,
        employer=_EMPLOYER,
        payment_dates={12: date(year + 1, 1, 13)},
        opening_state=opening,
    )


def test_holds_the_competence_years_paid_in_the_tax_year() -> None:
    """A late December of 2026 and the year 2027, as a tuple."""
    plan = TaxYearPlan(tax_year=2027, competence_years=[_year(2026), _year(2027)])  # type: ignore[arg-type]

    assert isinstance(plan.competence_years, tuple)
    assert [p.year for p in plan.competence_years] == [2026, 2027]
    assert plan.opening_state is None


@pytest.mark.parametrize(
    ("years", "field", "match"),
    [
        ((), "TaxYearPlan.competence_years", "at least one"),
        (
            (_year(2026), _year(2026)),
            "TaxYearPlan.competence_years[1]",
            "appear once",
        ),
        ((_year(2028),), "TaxYearPlan.competence_years[0]", "not after"),
        (
            (_year(2027, PeriodState.zero()),),
            "TaxYearPlan.competence_years[0].opening_state",
            "carries no opening state",
        ),
        (("2027",), "TaxYearPlan.competence_years[0]", "CompetenceYearPlan"),
    ],
    ids=["empty", "twice", "later year", "own opening state", "not a plan"],
)
def test_rejects_competence_years_that_cannot_be_paid_in_the_year(
    years: tuple[object, ...], field: str, match: str
) -> None:
    """Each competence year appears once, not after the tax year, unopened."""
    with pytest.raises(InvalidInputError, match=match) as info:
        TaxYearPlan(tax_year=2027, competence_years=years)  # type: ignore[arg-type]

    assert info.value.field == field
    assert info.value.feature == "tax_year_plan"


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        ({"tax_year": "2027"}, "TaxYearPlan.tax_year"),
        ({"tax_year": 1969}, "TaxYearPlan.tax_year"),
        ({"tax_year": 10000}, "TaxYearPlan.tax_year"),
        ({"opening_state": "zero"}, "TaxYearPlan.opening_state"),
        ({"current_year": 2027}, "TaxYearPlan.current_year"),
        ({"competence_years": "2027"}, "TaxYearPlan.competence_years"),
    ],
)
def test_rejects_fields_of_the_wrong_type(
    kwargs: dict[str, object], field: str
) -> None:
    """The tax year is an int, the opening state a PeriodState."""
    fields: dict[str, object] = {"tax_year": 2027, "competence_years": (_year(2027),)}
    with pytest.raises(InvalidInputError) as info:
        TaxYearPlan(**(fields | kwargs))  # type: ignore[arg-type]

    assert info.value.field == field
    assert info.value.feature == "tax_year_plan"


@pytest.mark.parametrize("tax_year", [1970, 9999])
def test_tax_year_inclusive_bounds_are_accepted(tax_year: int) -> None:
    """The first and last supported tax years are valid."""
    plan = TaxYearPlan(tax_year, (_year(1970),))
    assert plan.tax_year == tax_year


def test_current_year_facts_must_be_of_the_tax_year() -> None:
    """Facts of 2026 do not describe tax year 2027."""
    facts = CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1))
    with pytest.raises(InvalidInputError, match="tax year 2026") as info:
        TaxYearPlan(tax_year=2027, competence_years=(_year(2027),), current_year=facts)

    assert info.value.field == "TaxYearPlan.current_year"


def test_current_year_facts_of_the_tax_year_are_kept() -> None:
    """Facts of the tax year are accepted as given."""
    facts = CurrentYearTaxFacts.employment_only(2027, date(2027, 1, 1))
    plan = TaxYearPlan(
        tax_year=2027, competence_years=(_year(2027),), current_year=facts
    )

    assert plan.current_year is facts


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
