"""The fine for an unjustified absence in the run (Turismo art. 139 c. 2).

Level 4 in March 2026, 1,660.69: a day is a 26th, 63.8727, and an hour a 172nd.
One day caps the fine at 5%, 3.19; the three hours of art. 138 are 28.97 and
the four of the law 38.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.events import DisciplinaryFineEvent
from ccnl_engine.personal_withholding.fine.rules import ccnl_cap
from ccnl_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.ccnl_engine.turismo_cases import MAIN, run

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationDecision, CalculationIssue

pytestmark = pytest.mark.census("turismo-federalberghi")

_DAY = date(2026, 3, 10)


def _fined(
    amount: str, absence: bool | None, days: int | None = None
) -> tuple[CalculationDecision, list[CalculationIssue]]:
    fine = DisciplinaryFineEvent(_DAY, Decimal(amount), absence, days)
    result = run("regular", 3, events=(fine,))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")
    return decision, [i for i in result.issues if i.capability == "disciplinary_fine"]


def test_six_days_have_the_cap_of_the_law_and_a_notice() -> None:
    """A fine of 20.00 is whole: the notice alone, the four hours as the cap."""
    decision, issues = _fined("20", True, 6)

    assert decision.amount == Decimal(20)
    assert decision.source is None
    assert decision.inputs == {
        "fine": Decimal(20),
        "withheld": Decimal(20),
        "cap_hours": Decimal(4),
        "cap": Decimal("38.62"),
    }
    (issue,) = issues
    assert (issue.code, issue.fact, issue.blocks) == (
        "disciplinary_fine_absence_uncapped",
        None,
        False,
    )
    assert issue.message == (
        "the CCNL caps no fine for an unjustified absence of 6 days: the fine is "
        "checked against four hours of base pay only (art. 7 c. 4 L. 300/1970)"
    )


@pytest.mark.parametrize(
    ("absence", "fact", "asked"),
    [
        (None, "unjustified_absence", "whether the fine of 3.20 is one"),
        (True, "absence_days", "its days"),
    ],
)
def test_a_cent_above_one_day_asks_for_the_missing_fact(
    absence: bool | None, fact: str, asked: str
) -> None:
    """3.19 needs no answer, 3.20 does; both are withheld."""
    decision, issues = _fined("3.20", absence)

    assert decision.amount == Decimal("3.20")
    (issue,) = issues
    assert (issue.code, issue.fact, issue.blocks) == (
        "disciplinary_fine_reason_unstated",
        fact,
        False,
    )
    assert issue.message == (
        "the CCNL caps the fine for an unjustified absence at 5% of a day of pay, "
        f"3.19, and the event does not say {asked}: state "
        f"DisciplinaryFineEvent.{fact}"
    )
    assert _fined("3.19", absence)[1] == []


@pytest.mark.parametrize(
    ("absence", "one_day"), [(None, "0.05"), (True, "0.05"), (False, None)]
)
def test_the_three_hours_hold_until_the_days_are_stated(
    absence: bool | None, one_day: str | None
) -> None:
    """The cap of one day stands beside them, unless the fine is another."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    cap = ccnl_cap(DisciplinaryFineEvent(_DAY, Decimal(5), absence), terms)

    assert cap is not None
    assert cap.rule.hours == Decimal(3)
    share = None if cap.absence_rule is None else cap.absence_rule.daily_share
    assert share == (None if one_day is None else Decimal(one_day))


def test_the_stated_days_take_the_place_of_the_three_hours() -> None:
    """Two days, a tenth of a day of pay, and no second cap."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    cap = ccnl_cap(DisciplinaryFineEvent(_DAY, Decimal(5), True, 2), terms)

    assert cap is not None
    assert (cap.rule.hours, cap.rule.daily_share) == (None, Decimal("0.10"))
    assert cap.absence_rule is None


@pytest.mark.parametrize("absence", [None, False])
def test_the_days_need_an_unjustified_absence(absence: bool | None) -> None:
    """They say nothing of another fine."""
    with pytest.raises(InvalidInputError) as raised:
        DisciplinaryFineEvent(_DAY, Decimal(5), absence, 2)
    assert raised.value.field == "DisciplinaryFineEvent.absence_days"
    assert raised.value.feature == "disciplinary_fine"
    assert str(raised.value).startswith(
        "DisciplinaryFineEvent.absence_days are those of an unjustified_absence"
    )
