"""The days of a fixed-term florovivaista the run does not know."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.absence.insured.term.policies import (
    DAYS_UNKNOWN,
    term_issues,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.services import bundled_repository
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    AGRI,
    FLOWERS,
    otd_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules

D = Decimal
_LONG_AGO = date(2025, 9, 1)
_NOTICE = "continuous_work_assumed"


def _rules() -> InjuryRules:
    work = load_ccnl(AGRI).work_rules
    assert work is not None
    rules = work.subsector_rules[FLOWERS].injury_rules
    assert rules is not None
    return rules


def _terms(
    hired: date | None = _LONG_AGO, *, permanent: bool = False, apprentice: bool = False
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


def _codes(
    on: date,
    last: date,
    *,
    terms: InsuredTerms | None = None,
    known: int | None = None,
    rules: InjuryRules | None = None,
) -> list[str]:
    event = WorkInjuryEvent(on, date(2027, 6, 30), top_up_days_in_year=known)
    found = term_issues(rules or _rules(), terms or _terms(), event, last)
    return [i.code for i in found]


@pytest.mark.parametrize(
    ("on", "last", "asked"),
    [
        (date(2026, 3, 2), date(2026, 3, 5), False),
        (date(2026, 3, 2), date(2026, 3, 6), True),
        (date(2026, 1, 1), date(2026, 3, 31), False),
        (date(2026, 1, 2), date(2026, 3, 31), True),
        (date(2026, 1, 20), date(2026, 2, 18), False),
        (date(2026, 1, 20), date(2026, 2, 19), True),
        (date(2026, 12, 1), date(2026, 12, 31), True),
        (date(2026, 12, 1), date(2027, 1, 31), False),
    ],
    ids=[
        "before-the-top-up",
        "first-day",
        "no-day-before",
        "a-day-before",
        "45-in-all",
        "46-in-all",
        "december",
        "the-new-year",
    ],
)
def test_the_days_before_are_asked_for_when_45_could_be_passed(
    on: date, last: date, *, asked: bool
) -> None:
    """The days of the year before the injury and those of this one."""
    assert _codes(on, last) == ([DAYS_UNKNOWN] if asked else [])


def test_the_days_before_the_right_are_not_possible_ones() -> None:
    """Hired on 1 January: from 31 January, 30 days to the eve of 2 March."""
    on = date(2026, 3, 2)
    hired = _terms(date(2026, 1, 1))
    assert _codes(on, date(2026, 3, 20), terms=hired) == []
    assert _codes(on, date(2026, 3, 21), terms=hired) == [DAYS_UNKNOWN]


def test_what_leaves_nothing_to_ask() -> None:
    """The days stated, another worker, another clause."""
    on, last = date(2026, 3, 2), date(2026, 3, 31)
    apart = _rules().model_copy(update={"fixed_term": None})
    event = WorkInjuryEvent(on, last)
    assert _codes(on, last, known=0) == []
    assert _codes(on, last, rules=apart) == []
    assert term_issues(None, _terms(), event, last) == ()
    assert term_issues(_rules(), _terms(None), event, last) == ()
    assert _codes(on, last, terms=_terms(permanent=True)) == []
    assert _codes(on, last, terms=_terms(apprentice=True)) == []


def test_the_issue_of_the_days() -> None:
    """A fact of the caller."""
    on, last = date(2026, 3, 2), date(2026, 3, 31)
    (issue,) = term_issues(_rules(), _terms(), WorkInjuryEvent(on, last), last)
    assert issue.code == "injury_top_up_days_unknown"
    assert issue.message == (
        "the CCNL tops up the injuries of a fixed-term worker for 45 days a year and "
        "those of earlier injuries of the year are not stated: they count as none; "
        "set WorkInjuryEvent.top_up_days_in_year"
    )
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.capability == "workplace_injury"
    assert (issue.cause, issue.fact) == (IssueCause.FACT, "top_up_days_in_year")


def test_the_top_up_that_starts_on_day_31_of_the_employment() -> None:
    """The days of work are assumed; both issues when the days are not known."""
    on, last = date(2026, 3, 2), date(2026, 3, 31)
    recent = _terms(date(2026, 2, 3))
    assert _codes(on, last, terms=recent) == [_NOTICE]
    (notice,) = term_issues(_rules(), recent, WorkInjuryEvent(on, last), last)
    assert notice.capability == "workplace_injury"
    long_clause = _rules().fixed_term
    assert long_clause is not None
    few = long_clause.model_copy(update={"annual_max_days": 1})
    bands = _rules().integration_bands
    at_once = bands[0].model_copy(update={"day_from": 1})
    rules = _rules().model_copy(
        update={"fixed_term": few, "integration_bands": (at_once, bands[1])}
    )
    on, last = date(2026, 3, 8), date(2026, 3, 31)
    codes = _codes(on, last, terms=_terms(date(2026, 2, 5)), rules=rules)
    assert codes == [DAYS_UNKNOWN, _NOTICE]


@pytest.mark.census("operai-agricoli-florovivaisti")
@pytest.mark.parametrize(
    ("known", "top_up", "codes"),
    [
        (None, "86.95", [DAYS_UNKNOWN]),
        (0, "86.95", []),
        (30, "66.35", []),
        (45, None, []),
    ],
)
def test_the_45_days_of_the_year_on_the_payslip(
    known: int | None, top_up: str | None, codes: list[str]
) -> None:
    """26 days of March: 15 of them after 30 of an earlier injury, none after 45."""
    injury = WorkInjuryEvent(
        date(2026, 3, 2), date(2026, 3, 31), top_up_days_in_year=known
    )
    result = otd_run(
        "20", injury, sector=FLOWERS, employment_period=EmploymentPeriod(_LONG_AGO)
    )
    amount = posted(result).get("evt0_intg")
    assert amount == (None if top_up is None else D(top_up))
    assert [i.code for i in result.issues if i.code == DAYS_UNKNOWN] == codes
