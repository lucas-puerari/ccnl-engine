"""Poste Italiane art. 83 (CCNL 2024, PDF p. 151).

Months of notice: 2 "fino a 5" years of service, 3 "oltre 5 e fino a 10", 4
"oltre 10"; on resignation "ridotti alla metà" (II): 1, 1 and a half, 2.  "I
termini di preavviso decorrono dall'1 o dal 16 di ciascun mese" (III): from
an act of 10 March 2026, the 16th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.census("poste-italiane-k700")
@pytest.mark.parametrize(
    ("hired", "cause", "months", "last_day"),
    [
        (date(2023, 1, 1), _D, "2", "2026-05-15"),
        (date(2018, 1, 1), _D, "3", "2026-06-15"),
        (date(2012, 1, 1), _D, "4", "2026-07-15"),
        (date(2023, 1, 1), _R, "1", "2026-04-15"),
        (date(2018, 1, 1), _R, "1.5", "2026-04-30"),
        (date(2012, 1, 1), _R, "2", "2026-05-15"),
    ],
    ids=["d-short", "d-middle", "d-long", "r-short", "r-middle", "r-long"],
)
def test_the_months_by_service(
    hired: date, cause: TerminationCause, months: str, last_day: str
) -> None:
    """The same table for the levels, halved on resignation."""
    worker = Leaver("poste-italiane-k700", "C", hired)
    reason = "notice_indemnity_due" if cause is _D else "notice_withheld_from_worker"

    due = decision(terminate(worker, date(2026, 3, 10), cause), reason)

    assert due.inputs["indemnity_months"] == Decimal(months)
    if cause is _D:
        assert due.inputs["notice_first_day"] == "2026-03-16"
        assert due.inputs["notice_last_day"] == last_day
