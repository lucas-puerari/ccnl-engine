"""Pubblici Esercizi FIPE: the caps of a fine (2018 scan pp. 110-112).

Art. 144 c. 1 c): "multa non superiore all'importo di tre ore di lavoro".  Art.
145 c. 2: "nel caso di assenza fino a tre giorni, una multa non eccedente
l'importo del cinque per cento della retribuzione non corrisposta e nel caso di
assenza fino a cinque giorni una multa non eccedente l'importo del dieci per
cento della retribuzione non corrisposta".

Level 4 in March 2026, 1,652.69 a month in both files: an hour is a 172nd,
9.6087, and a day a 26th, 63.565.  Three hours are 28.83, the four of the law
38.43.  An unjustified absence of one day 5% of 63.565 = 3.18, of four days 10%
of 254.26 = 25.43.  Five days would be 31.78: art. 144 c. 7 a) names those
absences among the cases of its fine and art. 145 does not set the three hours
aside, so they stop it first, as past the five days (general criterion).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, MAIN, run


@pytest.mark.parametrize("ccnl", [MAIN, CATERING])
@pytest.mark.parametrize(
    ("absence", "days", "cap", "page"),
    [
        (False, None, "28.83", "110"),
        (True, 1, "3.18", "112"),
        (True, 4, "25.43", "112"),
        (True, 5, "28.83", "110"),
        (True, 6, "28.83", "110"),
    ],
    ids=["other-reason", "one-day", "four-days", "five-days", "six-days"],
)
def test_a_fine_stops_at_the_cap_of_its_reason(
    ccnl: str, absence: bool, days: int | None, cap: str, page: str
) -> None:
    """A fine of 50.00 is withheld up to the cap, with its page."""
    event = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(50), absence, days)
    result = run(3, ccnl=ccnl, events=(event,))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")
    assert decision.amount == Decimal(cap)
    assert decision.source is not None
    assert decision.source.page == page
