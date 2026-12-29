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
- six days: past art. 139, the three hours.

Art. 138 c. 7 a) names among the cases of its fine "assenze ingiustificate dal
lavoro per più giorni consecutivi, fino ad un massimo di cinque giorni", and art.
139 does not set its cap aside: both hold, and five days stop at 28.97 (28.85),
by the general criterion.  The reading not taken: art. 139 as the special clause
in place of the three hours, 31.94 (31.81).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )

_DAY = date(2026, 3, 10)
_ABOVE = "disciplinary_fine_above_cap"
_UNSTATED = "disciplinary_fine_reason_unstated"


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
        (SMALL, 1, "3.18"),
        (SMALL, 4, "25.45"),
    ],
)
def test_the_fine_of_an_absence_is_a_share_of_its_pay(
    ccnl: str, days: int, cap: str
) -> None:
    """Up to four days it stays below the three hours."""
    decision, issues = _fined("40", absence=True, days=days, ccnl=ccnl)
    assert decision.amount == Decimal(cap)
    assert decision.source is not None
    assert decision.source.page == "131"
    assert list(issues) == [_ABOVE]


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
@pytest.mark.parametrize("days", [5, 6])
def test_no_absence_passes_the_three_hours(ccnl: str, days: int) -> None:
    """Five days are 31.94 (31.81) at 10%: the cap of every fine comes first."""
    decision, issues = _fined("40", absence=True, days=days, ccnl=ccnl)
    assert decision.amount == Decimal("28.97" if ccnl == MAIN else "28.85")
    assert decision.source is not None
    assert decision.source.page == "130"
    assert list(issues) == [_ABOVE]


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
