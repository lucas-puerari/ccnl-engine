"""The injury of a fixed-term florovivaista: its days and the pay INAIL counts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.injury.models import InjuryRules
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.absence.insured.term.models import FixedTermInjury
from italian_payroll_engine.absence.insured.term.rules import (
    fixed_term_rules,
    hourly_percentages,
    with_percentages,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.services import bundled_repository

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


def _days(
    rules: InjuryRules, hired: date, injury_on: date, used: int = 0
) -> list[tuple[int | None, Decimal]]:
    worker = fixed_term_rules(rules, _terms(hired=hired), injury_on, used)
    return [(b.day_from, b.rate) for b in worker.integration_bands]


@pytest.mark.parametrize(
    ("used", "days"),
    [
        (0, [(4, D(1)), (49, D(0))]),
        (30, [(4, D(1)), (19, D(0))]),
        (45, [(4, D(0))]),
        (60, [(4, D(0))]),
    ],
)
@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_days_of_an_earlier_injury_are_taken_off(
    used: int, days: list[tuple[int, Decimal]]
) -> None:
    """Art. 62: 45 days 'in un anno', not for each injury."""
    assert _days(_rules(), date(2025, 9, 1), _INJURY, used) == days


@pytest.mark.parametrize(
    ("injury_on", "used", "days"),
    [
        (date(2026, 12, 1), 0, [(4, D(1)), (31, D(1)), (76, D(0))]),
        (date(2026, 12, 1), 40, [(4, D(1)), (9, D(0)), (31, D(1)), (76, D(0))]),
        (date(2026, 7, 1), 0, [(4, D(1)), (49, D(0))]),
        (date(2026, 7, 6), 0, [(4, D(1)), (49, D(0)), (179, D(1)), (184, D(0))]),
        (date(2026, 12, 29), 45, [(4, D(1)), (49, D(0))]),
    ],
    ids=["across", "across-with-days-used", "within", "held-to-day-184", "next-year"],
)
def test_the_new_year_has_days_of_its_own(
    injury_on: date, used: int, days: list[tuple[int, Decimal]]
) -> None:
    """45 more from 1 January, up to the day that ends the 180 of a permanent."""
    assert _days(_rules(), date(2025, 9, 1), injury_on, used) == days


def test_the_right_that_comes_after_the_180_days() -> None:
    """A clause of 400 days of employment: no day of the injury is topped up."""
    late = _rules().model_copy(
        update={"fixed_term": FixedTermInjury(from_day=400, annual_max_days=45)}
    )
    hired = date(2026, 3, 1)

    assert _days(late, hired, _INJURY) == [(398, D(0))]
    edge = {"fixed_term": FixedTermInjury(from_day=186, annual_max_days=45)}
    assert _days(late.model_copy(update=edge), hired, _INJURY) == [(184, D(0))]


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
    """The days are those of a band of the permanent workers, up to its end."""
    clause = _rules().model_dump()

    for bands in ((), clause["integration_bands"][:1]):
        with pytest.raises(ValidationError, match="topped up by bands that end at 0"):
            InjuryRules.model_validate({**clause, "integration_bands": bands})
