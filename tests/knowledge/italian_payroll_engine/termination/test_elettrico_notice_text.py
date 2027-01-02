"""Elettrico art. 26 c. 2 (CCNL 2025, PDF pp. 83-84).

"Il preavviso nei confronti dei lavoratori in possesso dei requisiti previsti
dalla legge per il pensionamento di vecchiaia è pari ad 8 giorni di
calendario."
"""

from __future__ import annotations

from datetime import date

import pytest

from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)


@pytest.mark.census("elettrico-elettricita-futura")
def test_eight_days_for_a_worker_who_can_retire() -> None:
    """Twelve years of service would otherwise give four months."""
    worker = Leaver(
        "elettrico-elettricita-futura",
        "B1",
        date(2014, 1, 1),
        roles=frozenset({"old_age_pension_eligible"}),
    )

    due = decision(terminate(worker, date(2026, 3, 10)), "notice_indemnity_due")

    assert due.inputs["unworked_days"] == "8"
