"""Turismo Federalberghi: the caps of a fine (2010 scan pp. 130-131).

Art. 138 c. 1 c): "multa non superiore all'importo di tre ore di lavoro".  Art.
139 c. 2: "nel caso di assenza fino a tre giorni, una multa non eccedente
l'importo del cinque per cento della retribuzione non corrisposta e nel caso di
assenza fino a cinque giorni una multa non eccedente l'importo del dieci per
cento della retribuzione non corrisposta".

Level 4 in March 2026, 1,660.69 a month (small hotels 1,653.98): an hour is a
172nd, 9.6552 (9.6162), and a day a 26th, 63.8727 (63.6146).  Three hours are
28.97 (28.85), the four of the law 38.62 (38.46).  An unjustified absence:

- one day 5% of 63.8727 = 3.19 (3.18), three days 9.58 (9.54);
- four days 10% of 255.49 = 25.55 (25.45), five days 31.94 (31.81);
- six days: no cap of the CCNL, the 38.62 of the law.

Art. 139 is the special clause and takes the place of the three hours.  The
reading not taken: art. 138 c. 7 a) names the unjustified absences among the
cases of the fine, and five days would stop at 28.97 (28.85).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.errors import InvalidInputError
from ccnl_engine.events import DisciplinaryFineEvent
from tests.knowledge.ccnl_engine.turismo_cases import MAIN, SMALL, run

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationDecision, CalculationIssue

_DAY = date(2026, 3, 10)
_ABOVE = "disciplinary_fine_above_cap"
_UNSTATED = "disciplinary_fine_reason_unstated"
_UNCAPPED = "disciplinary_fine_absence_uncapped"


def _fined(
    amount: str,
    absence: bool | None = None,
    days: int | None = None,
    ccnl: str = MAIN,
) -> tuple[CalculationDecision, dict[str, CalculationIssue]]:
    event = DisciplinaryFineEvent(_DAY, Decimal(amount), absence, days)
    result = run("regular", 3, ccnl=ccnl, events=(event,))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")
    issues = {i.code: i for i in result.issues if i.capability == "disciplinary_fine"}
    return decision, issues


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
def test_a_fine_stops_at_three_hours(ccnl: str) -> None:
    """28.97 of a fine of 40.00, whatever its reason but an absence."""
    decision, issues = _fined("40", absence=False, ccnl=ccnl)
    assert decision.amount == Decimal("28.97" if ccnl == MAIN else "28.85")
    assert decision.source is not None
    assert decision.source.page == "130"
    assert list(issues) == [_ABOVE]


@pytest.mark.parametrize(
    ("ccnl", "days", "cap"),
    [
        (MAIN, 1, "3.19"),
        (MAIN, 3, "9.58"),
        (MAIN, 4, "25.55"),
        (MAIN, 5, "31.94"),
        (SMALL, 1, "3.18"),
        (SMALL, 5, "31.81"),
    ],
)
def test_the_fine_of_an_absence_is_a_share_of_its_pay(
    ccnl: str, days: int, cap: str
) -> None:
    """Five days pass the three hours: art. 139 is the special clause."""
    decision, issues = _fined("40", absence=True, days=days, ccnl=ccnl)
    assert decision.amount == Decimal(cap)
    assert decision.source is not None
    assert decision.source.page == "131"
    assert list(issues) == [_ABOVE]


def test_a_longer_absence_has_the_cap_of_the_law_alone() -> None:
    """The clause stops at five days: a notice says the rest is not capped."""
    decision, issues = _fined("40", absence=True, days=6)
    assert decision.amount == Decimal("38.62")
    assert decision.source is None
    assert list(issues) == [_UNCAPPED, _ABOVE]
    assert issues[_UNCAPPED].message == (
        "the CCNL caps no fine for an unjustified absence of 6 days: the fine is "
        "checked against four hours of base pay only (art. 7 c. 4 L. 300/1970)"
    )
    assert not issues[_UNCAPPED].blocks


@pytest.mark.parametrize(
    ("absence", "fact", "asked"),
    [
        (None, "unjustified_absence", "whether the fine of 10 is one"),
        (True, "absence_days", "its days"),
    ],
)
def test_a_reason_or_days_not_stated_keep_the_three_hours(
    absence: bool | None, fact: str, asked: str
) -> None:
    """10.00 is above the 3.19 of one day: the notice asks for what lacks."""
    decision, issues = _fined("10", absence)
    assert decision.amount == Decimal(10)
    assert list(issues) == [_UNSTATED]
    assert issues[_UNSTATED].fact == fact
    assert issues[_UNSTATED].message == (
        "the CCNL caps the fine for an unjustified absence at 5% of a day of pay, "
        f"3.19, and the event does not say {asked}: state "
        f"DisciplinaryFineEvent.{fact}"
    )
    assert _fined("3.19", absence)[1] == {}


@pytest.mark.parametrize("absence", [None, False])
def test_days_without_an_unjustified_absence_are_refused(absence: bool | None) -> None:
    """The days say nothing of another fine."""
    with pytest.raises(InvalidInputError, match="those of an unjustified") as raised:
        DisciplinaryFineEvent(_DAY, Decimal(5), absence, 2)
    assert raised.value.field == "DisciplinaryFineEvent.absence_days"
