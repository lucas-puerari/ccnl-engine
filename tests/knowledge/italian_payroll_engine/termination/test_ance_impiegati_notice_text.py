"""ANCE impiegati, art. 71 of the coordinated text of 2025 (PDF pp. 53-54).

Categories to levels by art. 77 (p. 56): 7 1a super and quadri, 6 1a, 5 2a,
4 quarto livello, 3 3a, 2 4a, 1 4a primo impiego.  Up to five years, over
five and up to ten, over ten:

- dismissal: 7-6 2, 3, 4 months; 5-4 1 and a half, 2, 3; 3-2-1 1, 1 and a
  half, 2;
- resignation, a table of its own: 7-6 1, 2, 3 months; 5-4 1, 1, 2; 3-2-1
  15 days, 1 month, 1 month.

"I termini di cui sopra decorrono dalla metà o dalla fine di ciascun mese
considerandosi come maggior termine di preavviso i giorni eventualmente
intercorrenti".  By hand, level 5 hired on 1 June 2025, act of 10 March
2026: the five days to the 15th are added and the months run from the 16th.
Monthly pay (1676.02 + 523.35 + 10.33) x 14 / 12 = 2577.9833:

- dismissal, 1 month and 15 days and 5 days: x 50 / 30 = 4296.64;
- resignation, 1 month and 5 days: x 35 / 30 = 3007.65.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    length,
    terminate,
    tfr_quota,
)

pytestmark = pytest.mark.census("edilizia-ance-impiegati")

_ID = "edilizia-ance-impiegati"
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_MONTH, _HALF = (1, 0), (1, 15)
_WORKER = Leaver(_ID, "5", date(2025, 6, 1), WorkerCategory.IMPIEGATO)
_ACT = date(2026, 3, 10)
_TRAINED = date(2026, 3, 20)


@pytest.mark.parametrize(
    ("levels", "dismissal", "resignation"),
    [
        ("76", ((2, 0), (3, 0), (4, 0)), (_MONTH, (2, 0), (3, 0))),
        ("54", (_HALF, (2, 0), (3, 0)), (_MONTH, _MONTH, (2, 0))),
        ("321", (_MONTH, _HALF, (2, 0)), ((0, 15), _MONTH, _MONTH)),
    ],
)
def test_the_two_tables(
    levels: str,
    dismissal: tuple[tuple[int, int], ...],
    resignation: tuple[tuple[int, int], ...],
) -> None:
    """Each cell of the two tables, at the ceilings of service."""
    for level in levels:
        got = [
            tuple(length(_ID, level, m, cause=c) for m in (60, 120, 121))
            for c in (_D, _R)
        ]
        assert got == [dismissal, resignation]


def test_the_days_before_the_sixteenth_add_to_the_indemnity() -> None:
    """Fifty thirtieths, from the day after the act to 30 April."""
    due = decision(terminate(_WORKER, _ACT), "notice_indemnity_due")

    assert due.amount == Decimal("4296.64")
    assert due.inputs["notice_first_day"] == "2026-03-11"
    assert due.inputs["notice_last_day"] == "2026-04-30"


def test_a_resignation_owes_its_own_term() -> None:
    """One month and the five days: not half of the dismissal term."""
    owed = decision(terminate(_WORKER, _ACT, _R), "notice_withheld_from_worker")

    assert owed.amount == Decimal("3007.65")


def test_the_indemnity_stays_out_of_the_tfr() -> None:
    """Art. 72 lists the base "esclusivamente": only the 0.50% of 4296.64 moves."""
    paid = terminate(_WORKER, _ACT)
    just = terminate(_WORKER, _ACT, just_cause=True)

    assert decision(just, "notice_not_owed").amount == 0
    assert tfr_quota(paid) - tfr_quota(just) == Decimal("-21.48")


@pytest.mark.parametrize(
    ("cause", "reason", "amount"),
    [
        (_D, "notice_indemnity_due", "3498.60"),
        (_R, "notice_withheld_from_worker", "2332.40"),
    ],
    ids=["dismissal", "resignation"],
)
def test_the_end_of_an_apprenticeship(
    cause: TerminationCause, reason: str, amount: str
) -> None:
    """The annex, PDF p. 84: from the end of the training, by the level.

    "Con preavviso decorrente dal medesimo termine [...] si rinvia agli artt.
    32 e 71 [...] con riferimento al livello di inquadramento
    dell'apprendista".  Training to 20 March, act of 10 March: from the 21st
    and not from the 16th, 1 month and a half of 2332.40 to 5 May; one month
    for a resignation.
    """
    leaver = Leaver(
        _ID,
        "5",
        date(2023, 3, 21),
        WorkerCategory.IMPIEGATO,
        apprentice_until(_TRAINED),
    )
    due = decision(terminate(leaver, _ACT, cause, ended=_TRAINED), reason)

    assert due.amount == Decimal(amount)
    if cause is _D:
        assert due.inputs["notice_first_day"] == "2026-03-21"
        assert due.inputs["notice_last_day"] == "2026-05-05"
