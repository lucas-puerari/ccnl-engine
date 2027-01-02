"""What a marriage leave takes off the month: the probation and the eighty hours."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.permit.marriage.rules import (
    in_probation,
    pay_not_owed,
    probation_notice,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    event_context,
    insured_request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.permit.models import MarriageLeaveRules
    from italian_payroll_engine.absence.insured.services import InsuredTerms

D = Decimal
_TEXTILE = "tessile-moda-artigianato-confartigianato"
_OPERAIO, _CLERK = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_MONDAY = date(2026, 3, 2)
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))
_HIRED = date(2026, 1, 1)
_ASKED = (
    "the CCNL pays the marriage leave after the periodo di prova: state its end "
    "(EmploymentPeriod.probation_until); the pay runs on meanwhile"
)


def _terms(
    *,
    category: WorkerCategory | None = _OPERAIO,
    period: EmploymentPeriod | None = None,
    sector: str | None = None,
    **facts: object,
) -> InsuredTerms:
    """Return the terms of a textile worker of level 3 in March 2026.

    Returns:
        The terms, 1,551.03 a month over 173 hours.
    """
    request = insured_request(3, slug=_TEXTILE, level="3", category=_OPERAIO)
    terms = present(event_context(request).insured)
    employer = EmployerProfile(headcount=Headcount(20), subsector=sector)
    return replace(terms, category=category, period=period, employer=employer, **facts)  # type: ignore[arg-type]


def _rules(**changes: object) -> MarriageLeaveRules:
    work = present(load_ccnl(_TEXTILE).work_rules)
    rules = present(present(work.insured_absence).marriage_leave)
    return rules.model_copy(update=changes)


def _leave(first: date, days: int = 15) -> tuple[date, ...]:
    return tuple(first + timedelta(n) for n in range(days))


_AFTER = _rules(after_probation=(_OPERAIO,), after_probation_subsectors=())
_NO_PROBATION = _rules(after_probation_subsectors=())


@pytest.mark.parametrize(
    ("rules", "category", "until", "found"),
    [
        (_AFTER, _OPERAIO, _MONDAY, True),
        (_AFTER, _OPERAIO, _MONDAY - timedelta(1), False),
        (_AFTER, _OPERAIO, None, False),
        (_AFTER, _CLERK, _MONDAY, False),
        (_AFTER, None, _MONDAY, False),
        (_NO_PROBATION, _OPERAIO, _MONDAY, False),
    ],
)
def test_the_probation_reaches_its_last_day(
    rules: MarriageLeaveRules,
    category: WorkerCategory | None,
    until: date | None,
    *,
    found: bool,
) -> None:
    """Of the categories of the clause alone, and never when not stated."""
    period = EmploymentPeriod(_HIRED, probation_until=until)
    terms = _terms(category=category, period=period)
    assert in_probation(rules, terms, _MONDAY) is found


def test_without_the_employment_no_probation_is_known() -> None:
    """The pay runs on, and the notice asks."""
    terms = _terms()
    assert not in_probation(_AFTER, terms, _MONDAY)
    assert probation_notice(_AFTER, terms, _MONDAY)


@pytest.mark.parametrize(
    ("rules", "hired", "until", "asked"),
    [
        (_AFTER, date(2025, 9, 3), None, True),
        (_AFTER, date(2025, 9, 2), None, False),
        (_AFTER, _HIRED, date(2026, 2, 1), False),
        (_NO_PROBATION, _HIRED, None, False),
    ],
    ids=["within-six-months", "six-months", "stated", "no-such-clause"],
)
def test_a_probation_not_stated_is_a_notice(
    rules: MarriageLeaveRules, hired: date, until: date | None, *, asked: bool
) -> None:
    """Six months are the longest of the law (D.Lgs. 104/2022 art. 7 c. 1)."""
    terms = _terms(period=EmploymentPeriod(hired, probation_until=until))
    issues = probation_notice(rules, terms, _MONDAY)
    assert [
        (i.code, i.fact, i.capability, i.status, i.blocks, i.message) for i in issues
    ] == (
        [
            (
                "marriage_leave_probation_unknown",
                "probation_until",
                "disability_permits",
                CalculationStatus.PROVISIONAL,
                False,
                _ASKED,
            )
        ]
        if asked
        else []
    )


@pytest.mark.parametrize(
    ("sector", "covered"),
    [
        (None, True),
        ("tessile_abbigliamento", True),
        ("occhialeria", True),
        ("pulitintolavanderie", True),
        ("ceramica", False),
        ("chimica", False),
        ("concia", False),
        ("vetro", False),
    ],
)
def test_the_subsector_controls_probation_even_without_a_category(
    sector: str | None, *, covered: bool
) -> None:
    """Art. 64 covers every worker of Area Tessile/Moda, not Area Chimica/Ceramica."""
    terms = _terms(category=None, sector=sector, period=EmploymentPeriod(_HIRED))
    known = replace(terms, period=EmploymentPeriod(_HIRED, probation_until=_MONDAY))
    rules = _rules()

    assert in_probation(rules, known, _MONDAY) is covered
    assert bool(probation_notice(rules, terms, _MONDAY)) is covered


@pytest.mark.parametrize(
    ("first", "units", "paid"),
    [
        (_MONDAY, 13, "775.52"),  # of 26 payable days, the Saturdays among them
        (date(2026, 3, 23), 8, "477.24"),
        (date(2026, 2, 20), 5, "298.28"),  # to 6 March
    ],
)
def test_in_the_probation_the_days_of_the_month_are_not_paid(
    first: date, units: int, paid: str
) -> None:
    """Twenty-sixths of 1,551.03, for the days of the leave in March alone."""
    terms = _terms(period=EmploymentPeriod(_HIRED, probation_until=_MARCH[1]))
    found = pay_not_owed(_AFTER, terms, present(terms.pay), _leave(first), _MARCH)
    assert found == (D(units), D(paid))


@pytest.mark.parametrize(
    ("facts", "hours", "paid"),
    [
        ({}, "8", "71.72"),
        ({"category": _CLERK}, "0", "0"),
        ({"category": _CLERK, "apprentice": True}, "8", "71.72"),
        ({"sector": "occhialeria"}, "8", "71.72"),
        ({"sector": "ceramica"}, "0", "0"),
        ({"week_days": 5}, "8", "71.72"),
        # Thirteen days of six hours and forty minutes are 86.67.
        ({"week_days": 6, "weekly_hours": D(39)}, "4.5", "40.34"),
        ({"employer": None}, "8", "71.72"),
    ],
    ids=[
        "operaio",
        "clerk",
        "apprentice",
        "eyewear",
        "ceramics",
        "five-days",
        "six-days",
        "no-employer",
    ],
)
def test_the_hours_beyond_the_eighty_are_not_paid(
    facts: dict[str, object], hours: str, paid: str
) -> None:
    """Art. 64: eleven working days from a Monday are 88 hours, 8 / 173 too many."""
    employer = facts.pop("employer", 0)
    terms = _terms(**facts)  # type: ignore[arg-type]
    if employer is None:
        terms = replace(terms, employer=None)
    found = pay_not_owed(_rules(), terms, present(terms.pay), _leave(_MONDAY), _MARCH)
    assert found == (D(hours), D(paid))


@pytest.mark.parametrize(
    ("first", "days", "hours"),
    [
        (_MONDAY, 12, 0),  # ten working days, to the Friday
        (_MONDAY, 5, 0),
        (_MONDAY, 16, 16),
        (date(2026, 2, 23), 15, 8),  # the eleventh is 9 March
        (date(2026, 3, 20), 15, 0),  # eight to the 31st, the rest in April
        (date(2026, 2, 9), 21, 0),  # all beyond the eighty hours in February
        (date(2025, 12, 29), 15, 0),
    ],
)
def test_the_hours_beyond_are_the_last_of_the_leave(
    first: date, days: int, hours: int
) -> None:
    """Only those that fall in the month of the run."""
    terms = _terms()
    found = pay_not_owed(
        _rules(), terms, present(terms.pay), _leave(first, days), _MARCH
    )
    assert found[0] == hours


@pytest.mark.parametrize(
    ("first", "month", "hours"),
    [
        (date(2026, 6, 1), 6, 0),  # with 2 June
        (date(2026, 6, 8), 6, 8),
        (date(2025, 12, 22), 1, 0),  # 25, 26 December and 1 January
        (date(2025, 12, 29), 1, 0),  # 1 and 6 January
    ],
)
def test_a_national_holiday_is_not_an_hour_of_the_leave(
    first: date, month: int, hours: int
) -> None:
    """It has a pay of its own: with one, eleven working days are ten."""
    terms = _terms()
    span = (date(2026, month, 1), date(2026, month, 30))
    found = pay_not_owed(_rules(), terms, present(terms.pay), _leave(first), span)
    assert found[0] == hours


def test_a_clause_without_hours_or_probation_takes_nothing() -> None:
    """The month runs on."""
    terms = _terms()
    rules = _NO_PROBATION.model_copy(update={"month_hours": None})
    found = pay_not_owed(rules, terms, present(terms.pay), _leave(_MONDAY), _MARCH)
    assert found == (D(0), D(0))
