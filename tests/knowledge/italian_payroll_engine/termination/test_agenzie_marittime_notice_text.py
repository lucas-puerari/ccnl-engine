"""Agenzie marittime art. 40 lett. D (CCNL 2021-2023, PDF p. 40).

Non-clerical staff: "sei giorni lavorativi"; on resignation "il 50% delle
misure sopra indicate", three.  The terms run "dal lunedì": for an act of
Wednesday 11 March 2026, from the 16th.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)


@pytest.mark.census("agenzie-marittime-i481")
@pytest.mark.parametrize(
    ("cause", "reason", "days"),
    [
        (TerminationCause.DISMISSAL, "notice_indemnity_due", "6"),
        (TerminationCause.RESIGNATION, "notice_withheld_from_worker", "3"),
    ],
    ids=["dismissal", "resignation"],
)
def test_the_working_days_of_non_clerical_staff(
    cause: TerminationCause, reason: str, days: str
) -> None:
    """Six working days, halved on resignation."""
    worker = Leaver(
        "agenzie-marittime-i481",
        "4",
        date(2022, 1, 1),
        category=WorkerCategory.OPERAIO,
    )

    due = decision(terminate(worker, date(2026, 3, 11), cause), reason)

    assert due.inputs["unworked_days"] == days
