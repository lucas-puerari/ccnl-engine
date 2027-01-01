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

from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )

pytestmark = pytest.mark.census("turismo-federalberghi")

_DAY = date(2026, 3, 10)


def _fined(
    amount: str, absence: bool | None, days: int | None = None
) -> tuple[CalculationDecision, list[CalculationIssue]]:
    fine = DisciplinaryFineEvent(_DAY, Decimal(amount), absence, days)
    result = run("regular", 3, events=(fine,))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")
    return decision, [i for i in result.issues if i.capability == "disciplinary_fine"]


def test_five_days_stop_at_the_three_hours() -> None:
    """Half a day of pay is 31.94: the ceiling, 28.97, comes first."""
    decision, issues = _fined("30", True, 5)

    assert decision.amount == Decimal("28.97")
    assert decision.source is not None
    assert decision.source.page == "130"
    assert decision.inputs == {
        "fine": Decimal(30),
        "withheld": Decimal("28.97"),
        "cap_hours": Decimal(4),
        "cap": Decimal("38.62"),
        "ccnl_cap_hours": Decimal(3),
        "ccnl_cap": Decimal("28.97"),
    }
    (issue,) = issues
    assert issue.message == (
        "the fine of 30 exceeds 3 hours of pay, 28.97 (CCNL): 28.97 is withheld "
        "and 1.03 is not"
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
