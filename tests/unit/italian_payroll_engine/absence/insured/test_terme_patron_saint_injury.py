"""The patron saint's day in a work injury, for the operai alone (Terme)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.holiday.rules import injury_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.holiday.category.rules import (
    HOLIDAY_CATEGORY_UNKNOWN,
)
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InjuryRules

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_SAINT = date(2026, 3, 24)
_SPAN = (date(2026, 3, 2), date(2026, 3, 31))
_WAITED = date(2026, 3, 5)
_EMPLOYER = EmployerProfile(headcount=Headcount(20), patron_saint_day="03-24")


def _rules() -> InjuryRules:
    work = present(load_ccnl("aziende-termali-federterme").work_rules)
    return present(present(work.insured_absence).injury)


@pytest.mark.parametrize(
    ("category", "days", "asked"),
    [(_O, {_SAINT}, 0), (_I, set(), 0), (None, set(), 1)],
    ids=["operaio", "impiegato", "unknown"],
)
def test_the_day_is_of_the_category_the_clause_names(
    category: WorkerCategory | None, days: set[date], asked: int
) -> None:
    """Paid to the operaio, not to the impiegato, asked when not known."""
    found, issues = injury_holidays(_rules(), _SPAN, _WAITED, _EMPLOYER, category)

    assert {day for day in found if day.year == 2026} == days
    assert [i.code for i in issues] == [HOLIDAY_CATEGORY_UNKNOWN] * asked
    assert all("workplace_injury" in repr(i) for i in issues)


@pytest.mark.parametrize(
    ("category", "paid", "asked"),
    [(_O, True, 0), (_I, False, 0), (None, False, 1)],
    ids=["operaio", "impiegato", "unknown"],
)
def test_a_worked_sunday_is_of_the_same_category(
    category: WorkerCategory | None, paid: bool, asked: int
) -> None:
    """A holiday on a Sunday worked follows the category of the clause too."""
    sunday = date(2026, 3, 22)
    found, issues = injury_holidays(
        _rules(), _SPAN, _WAITED, None, category, frozenset({sunday})
    )

    assert found == (frozenset({sunday}) if paid else frozenset())
    assert [i.code for i in issues] == [HOLIDAY_CATEGORY_UNKNOWN] * asked


def test_nothing_is_covered_without_the_clause_or_the_day() -> None:
    """No rules, no holiday clause or no employer: no day and no issue."""
    silent = _rules().model_copy(update={"holiday": None})
    for rules, employer in ((None, _EMPLOYER), (silent, _EMPLOYER), (_rules(), None)):
        found = injury_holidays(rules, _SPAN, _WAITED, employer, None)
        assert found == (frozenset(), ())


@pytest.mark.parametrize(
    ("first", "last", "asked"),
    [
        (date(2026, 3, 24), date(2026, 3, 24), 1),
        (date(2026, 3, 25), date(2026, 3, 31), 0),
        (date(2026, 3, 2), date(2026, 3, 23), 0),
    ],
    ids=["that-day-alone", "from-the-day-after", "to-the-day-before"],
)
def test_the_category_is_asked_for_a_day_of_the_injury(
    first: date, last: date, asked: int
) -> None:
    """A patron saint's day outside the injury leaves nothing open."""
    _, issues = injury_holidays(_rules(), (first, last), _WAITED, _EMPLOYER, None)

    assert len(issues) == asked


@pytest.mark.parametrize(
    ("waiting_end", "carenza", "asked"),
    [
        (_SAINT, "1", 0),
        (date(2026, 3, 23), "1", 1),
        (_SAINT, "0.99", 1),
        (_SAINT, None, 1),
    ],
    ids=["paid-whole", "after-the-waiting", "paid-in-part", "carenza-silent"],
)
def test_a_waiting_day_paid_whole_is_not_asked(
    waiting_end: date, carenza: str | None, asked: int
) -> None:
    """The category changes nothing on a day the employer pays at 100%."""
    rate = None if carenza is None else Decimal(carenza)
    rules = _rules().model_copy(update={"carenza_rate": rate})
    _, issues = injury_holidays(rules, _SPAN, waiting_end, _EMPLOYER, None)

    assert len(issues) == asked
