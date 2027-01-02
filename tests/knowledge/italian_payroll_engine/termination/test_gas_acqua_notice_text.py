"""Gas-Acqua art. 43 cc. 2-3 (CCNL 2025, PDF p. 123).

"Il preavviso nei confronti dei lavoratori in possesso dei requisiti previsti
dalla legge per il pensionamento di vecchiaia è pari a 8 giorni di
calendario"; on resignation "i termini suddetti sono ridotti alla metà", 4
days.  "I termini decorrono dalla metà o dalla fine di ciascun mese": from an
act of 10 March 2026, the 16th.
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


@pytest.mark.census("gas-acqua-utilitalia")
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
    """Whatever the service, with the role stated."""
    worker = Leaver(
        "gas-acqua-utilitalia",
        "3",
        date(2018, 1, 1),
        roles=frozenset({"old_age_pension_eligible"}),
    )

    due = decision(terminate(worker, date(2026, 3, 10), cause), reason)

    assert due.inputs["unworked_days"] == days
