"""Elettrico art. 26 c. 2 (CCNL 2025, PDF p. 83).

"Il preavviso nei confronti dei lavoratori in possesso dei requisiti previsti
dalla legge per il pensionamento di vecchiaia è pari ad 8 giorni di
calendario."  C. 3: "I predetti termini sono ridotti alla metà nel caso in cui il
rapporto di lavoro sia risolto dal lavoratore", 4 days.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)


@pytest.mark.census("elettrico-elettricita-futura")
@pytest.mark.parametrize(
    ("cause", "reason", "days"),
    [
        (TerminationCause.DISMISSAL, "notice_indemnity_due", "8"),
        (TerminationCause.RESIGNATION, "notice_withheld_from_worker", "4"),
    ],
    ids=["dismissal", "resignation"],
)
def test_the_days_of_a_worker_who_can_retire(
    cause: TerminationCause, reason: str, days: str
) -> None:
    """Twelve years of service would otherwise give four months."""
    worker = Leaver(
        "elettrico-elettricita-futura",
        "B1",
        date(2014, 1, 1),
        roles=frozenset({"old_age_pension_eligible"}),
    )

    due = decision(terminate(worker, date(2026, 3, 10), cause), reason)

    assert due.inputs["unworked_days"] == days
