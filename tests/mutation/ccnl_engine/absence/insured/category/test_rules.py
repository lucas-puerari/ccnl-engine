"""A maternity top-up for some categories of workers alone.

The clause here: whole pay for four months, for impiegati and quadri, with a
holiday target that is for everybody.  The leave starts on 10 January, so the
four months end on 9 May.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from ccnl_engine.absence.insured.category.rules import (
    MATERNITY_CATEGORY_UNKNOWN,
    category_top_up,
)
from ccnl_engine.absence.insured.maternity_rules import MaternityRules
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.events import MaternityLeaveEvent
from ccnl_engine.inputs import WorkerCategory
from ccnl_engine.types import present

_O, _I, _Q = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO
_LEAVE = MaternityLeaveEvent(date(2026, 1, 10), date(2026, 6, 10))


def _rules(**changes: object) -> MaternityRules:
    work = present(load_ccnl("turismo-federalberghi").work_rules)
    clause = present(present(work.insured_absence).maternity)
    provenance = clause.provenance.model_dump()
    data: dict[str, object] = {
        "integration_rate": Decimal(1),
        "integration_months": 4,
        "integration_categories": (_I, _Q),
        "holiday": {"rate": Decimal(1), "provenance": provenance},
        "provenance": provenance,
    }
    return MaternityRules.model_validate(data | changes)


def test_the_named_categories_keep_the_top_up() -> None:
    """Impiegati and quadri; every category when the clause names none."""
    rules = _rules()
    assert category_top_up(rules, _I, _LEAVE, date(2026, 2, 1)) == (rules, ())
    assert category_top_up(rules, _Q, _LEAVE, date(2026, 2, 1)) == (rules, ())
    every = _rules(integration_categories=())
    assert category_top_up(every, None, _LEAVE, date(2026, 2, 1)) == (every, ())
    assert category_top_up(None, None, _LEAVE, date(2026, 2, 1)) == (None, ())


def test_the_others_keep_the_holiday_alone() -> None:
    """The operaia: no share and no length, the holiday target stays, no issue."""
    found, issues = category_top_up(_rules(), _O, _LEAVE, date(2026, 2, 1))
    without = present(found)
    assert issues == ()
    assert without.integration_rate is None
    assert without.integration_end(date(2026, 1, 10)) is None
    assert without.holiday == _rules().holiday


@pytest.mark.parametrize(
    "length",
    [
        {"integration_months": None, "integration_days": 120},
        {"integration_months": None, "integration_whole_leave": True},
        {"next_integration_rate": Decimal("0.5"), "next_integration_days": 30},
    ],
    ids=["days", "whole-leave", "second-period"],
)
def test_no_length_is_left_without_the_top_up(length: dict[str, object]) -> None:
    """Whatever length the clause states, what remains is a valid set of rules."""
    without = _rules(**length).without_top_up()
    assert without == _rules(
        integration_rate=None, integration_months=None, integration_categories=()
    )


def test_an_unknown_category_is_asked() -> None:
    """The leave is paid without the top-up, incomplete, naming the fact."""
    found, (issue,) = category_top_up(_rules(), None, _LEAVE, date(2026, 5, 9))
    assert present(found).integration_rate is None
    assert issue.code == MATERNITY_CATEGORY_UNKNOWN == "maternity_category_unknown"
    assert issue.capability == "maternity_leave"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "category"
    assert issue.message == (
        "the CCNL tops up the maternity leave of some categories (impiegato, "
        "quadro) alone, and neither the level nor the request gives the "
        "category: the leave is paid without the top-up; state "
        "Employment.category"
    )


def test_nothing_is_asked_after_the_top_up() -> None:
    """From 10 May every category has the same pay; an earlier event counts."""
    assert category_top_up(_rules(), None, _LEAVE, date(2026, 5, 10))[1] == ()
    later = MaternityLeaveEvent(
        date(2026, 5, 10), date(2026, 6, 10), first_day_of_leave=date(2026, 1, 10)
    )
    assert category_top_up(_rules(), None, later, date(2026, 5, 10))[1] == ()
    no_length = _rules().model_copy(update={"integration_months": None})
    assert category_top_up(no_length, None, _LEAVE, date(2026, 2, 1))[1] == ()


@pytest.mark.parametrize(
    "changes",
    [
        {"integration_rate": None, "integration_months": None},
        {
            "next_integration_rate": Decimal("0.5"),
            "next_integration_days": 30,
            "parental_sixth_month": True,
        },
    ],
    ids=["no-length", "parental-month"],
)
def test_a_category_needs_a_top_up_of_the_leave(changes: dict[str, object]) -> None:
    """No length to limit, or a parental month that would not go by category."""
    message = "a top-up by category requires a length, and no parental month"
    with pytest.raises(ValidationError, match=message):
        _rules(**changes)
