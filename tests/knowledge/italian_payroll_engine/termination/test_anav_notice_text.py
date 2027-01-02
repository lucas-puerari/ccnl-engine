"""Noleggio autobus ANAV art. 40 (CCNL of 6 October 2022, PDF p. 54).

"Livelli Q1, Q2 e A1: mesi 4; Livelli A2 e B1: mesi 3; Livelli B2, B3 e C1:
mesi 2; Livelli C2, C3 e C4: giorni 15"; resignation "ridotti al 50%"; the
terms run "dalla data dell'effettiva comunicazione" (c. 3).

Act of 10 March 2026, the employment ends that day: the notice runs from the
10th and the indemnity takes the days after it.  The monthly pay with the
13th and 14th is (tabellare + contingenza + EDR + EDR 2025) x 14 / 12:
A1 (1682.05 + 529.75 + 10.33 + 59.70) x 14/12 = 2662.135, C2 (1126.97 +
517.26 + 10.33 + 40.00) x 14/12 = 1976.9867.  A1: 4 months to 9 July are 122
days, 121 unworked, 2662.135 x 4 x 121/122 = 10561.26; resigning, 2 months
to 9 May, 2662.135 x 2 x 60/61 = 5236.99.  C2: 15 days to the 24th, 14
unworked, 1976.9867 x 14/30 = 922.59; resigning, half of 15 is 7.5 days,
read as 7: 1976.9867 x 6/30 = 395.40.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.census("noleggio-autobus-conducente-anav")
@pytest.mark.parametrize(
    ("level", "cause", "last_day", "amount"),
    [
        ("A1", _D, "2026-07-09", "10561.26"),
        ("A1", _R, "2026-05-09", "5236.99"),
        ("C2", _D, "2026-03-24", "922.59"),
        ("C2", _R, "2026-03-16", "395.40"),
    ],
    ids=["a1-dismissal", "a1-resignation", "c2-dismissal", "c2-resignation"],
)
def test_the_indemnity_in_lieu_of_the_notice(
    level: str, cause: TerminationCause, last_day: str, amount: str
) -> None:
    """The dismissal pays it, the resignation is withheld from the worker."""
    worker = Leaver(
        "noleggio-autobus-conducente-anav",
        level,
        date(2025, 6, 1),
        WorkerCategory.IMPIEGATO,
    )
    due = decision(
        terminate(worker, date(2026, 3, 10), cause),
        "notice_indemnity_due" if cause is _D else "notice_withheld_from_worker",
    )

    assert due.amount == Decimal(amount)
    if cause is _D:
        assert due.inputs["notice_last_day"] == last_day
