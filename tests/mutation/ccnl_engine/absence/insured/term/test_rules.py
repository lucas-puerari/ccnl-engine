"""The injury of a fixed-term florovivaista: its days and the pay INAIL counts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from ccnl_engine.absence.insured.injury_models import InjuryRules
from ccnl_engine.absence.insured.rules import MonthPay
from ccnl_engine.absence.insured.services import InsuredTerms
from ccnl_engine.absence.insured.term.models import FixedTermInjury
from ccnl_engine.absence.insured.term.rules import (
    fixed_term_rules,
    hourly_percentages,
    with_percentages,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.services import bundled_repository

D = Decimal
_INJURY = date(2026, 3, 2)


def _rules() -> InjuryRules:
    work = load_ccnl("operai-agricoli-florovivaisti").work_rules
    assert work is not None
    rules = work.subsector_rules["florovivaisti"].injury_rules
    assert rules is not None
    return rules


def _terms(
    *, permanent: bool = False, apprentice: bool = False, hired: date | None = None
) -> InsuredTerms:
    return InsuredTerms(
        employed=None,
        pay=None,
        rates=bundled_repository().load_insured_absence_rates(),
        rules=None,
        hourly_divisor=D(169),
        weekly_hours=D(39),
        permanent=permanent,
        apprentice=apprentice,
        rule="r",
        rule_version="1",
        period=None if hired is None else EmploymentPeriod(hired),
    )


@pytest.mark.parametrize(
    ("hired", "first"),
    [
        (date(2025, 9, 1), 4),
        (date(2026, 2, 3), 4),
        (date(2026, 2, 4), 4),
        (date(2026, 2, 5), 5),
        (date(2026, 3, 1), 29),
    ],
    ids=["long-ago", "a-day-before", "same-day", "a-day-after", "just-hired"],
)
@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_45_days_start_on_day_31_of_the_employment(hired: date, first: int) -> None:
    """Day 4 of 2 March is 6 March, day 31 of who is hired on 4 February."""
    bands = fixed_term_rules(_rules(), _terms(hired=hired), _INJURY).integration_bands

    assert [(b.day_from, b.month_from, b.rate) for b in bands] == [
        (first, None, D(1)),
        (first + 45, None, D(0)),
    ]


@pytest.mark.parametrize(
    "terms",
    [_terms(permanent=True), _terms(apprentice=True)],
    ids=["permanent", "apprentice"],
)
def test_the_others_keep_the_180_days(terms: InsuredTerms) -> None:
    """The bands of art. 62 for the operaio a tempo indeterminato."""
    assert fixed_term_rules(_rules(), terms, _INJURY) == _rules()


def test_a_clause_without_the_fixed_term_is_unchanged() -> None:
    """No days of a fixed-term worker set apart."""
    rules = _rules().model_copy(update={"fixed_term": None})

    assert fixed_term_rules(rules, _terms(), _INJURY) == rules


def test_the_law_alone_without_the_hiring_day() -> None:
    """The run cannot tell day 31 of the employment."""
    rules = fixed_term_rules(_rules(), _terms(), _INJURY)

    assert rules.integration_bands == ()


def test_the_percentages_of_every_worker() -> None:
    """The terzo elemento 30.44%, not the element of the fourth year."""
    ccnl = load_ccnl("operai-agricoli-florovivaisti")
    clause = ccnl.parameters.fixed_term_pay
    assert clause is not None
    fixed = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"hourly_pay": clause.hourly_pay}
            )
        }
    )

    assert hourly_percentages(ccnl, _INJURY) is None
    assert hourly_percentages(fixed, _INJURY) == D("0.3044")


def test_the_pay_inail_counts() -> None:
    """30.44% of a year is 3.6528 months beyond the twelve."""
    pay = MonthPay(
        chain=MonthlyPayChain(D(1000), D(0), ()),
        quota=None,  # type: ignore[arg-type]
        extra_months=2,
        employee_rate=D(0),
    )
    rules = _rules()
    apart = rules.model_copy(update={"fixed_term": None})

    assert with_percentages(rules, pay, D("0.3044")).extra_months == D("3.6528")
    assert with_percentages(rules, pay, None) is pay
    assert with_percentages(None, pay, D("0.3044")) is pay
    assert with_percentages(apart, pay, D("0.3044")) is pay


@pytest.mark.parametrize("field", ["from_day", "annual_max_days"])
def test_the_days_start_from_one(field: str) -> None:
    """Zero days are no clause."""
    days = {"from_day": 1, "annual_max_days": 1}
    assert FixedTermInjury(**days)
    with pytest.raises(ValidationError, match=field):
        FixedTermInjury(**{**days, field: 0})


def test_the_clause_needs_a_band() -> None:
    """The days are those of a band of the permanent workers."""
    data = {**_rules().model_dump(), "integration_bands": ()}

    with pytest.raises(
        ValidationError, match="the injury of a fixed-term worker is topped up by a"
    ):
        InjuryRules.model_validate(data)
