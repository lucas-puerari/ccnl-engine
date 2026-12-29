"""Vigilanza FEDERDAT, guards: art. 135 of the CCNL of 9 July 2026.

PDF p. 67, page image; art. 118 of the CCNL of 4 May 2023 (PDF p. 67) prints
the same terms.  "a) fino a cinque anni di servizio compiuti: mesi due per
il Quadro e il primo livello; mesi uno per il secondo livello; giorni
quindici per gli altri livelli; b) oltre i cinque anni e fino a dieci [...]
mesi tre [...] mesi uno [...] giorni quindici; c) oltre i dieci anni di
servizio: mesi quattro per il Quadro e il primo livello."  Point c) does not
name the other levels: they keep the term of point b).

By hand, hired on 1 June 2023, act of 10 March 2026, from the 16th, minimo x
14 / 12: Q 2068.30, 2 x 2413.0167 = 4826.03; II 1674.65, 1953.76; IV
1338.85, 1561.9917 / 2 = 781.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
)

pytestmark = pytest.mark.census("vigilanza-privata-federdat-gpg")

_ID = "vigilanza-privata-federdat-gpg"
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
_HIRED, _ACT = date(2023, 6, 1), date(2026, 3, 10)


@_BOTH
@pytest.mark.parametrize(
    ("months", "first", "second", "others"),
    [
        (60, (2, 0), (1, 0), (0, 15)),
        (120, (3, 0), (1, 0), (0, 15)),
        (121, (4, 0), (1, 0), (0, 15)),
    ],
    ids=["up-to-five", "five-to-ten", "over-ten"],
)
def test_the_table(
    months: int,
    first: tuple[int, int],
    second: tuple[int, int],
    others: tuple[int, int],
    cause: TerminationCause,
) -> None:
    """Each point of the article, levels II to VI unchanged past ten years."""
    assert {
        lv: length(_ID, lv, months, cause=cause)
        for lv in ("Q", "I", "II", "III", "IV", "V", "VI")
    } == {
        "Q": first,
        "I": first,
        "II": second,
        "III": others,
        "IV": others,
        "V": others,
        "VI": others,
    }


@pytest.mark.parametrize(
    ("level", "amount", "last"),
    [
        ("Q", "4826.03", "2026-05-15"),
        ("II", "1953.76", "2026-04-15"),
        ("IV", "781.00", "2026-03-30"),
    ],
)
def test_the_indemnity_of_a_dismissal(level: str, amount: str, last: str) -> None:
    """From the 16th, "dalla metà o dalla fine del mese"."""
    due = decision(terminate(Leaver(_ID, level, _HIRED), _ACT), "notice_indemnity_due")

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == last


def test_the_worker_who_resigns_owes_the_same() -> None:
    """Owed by "il recedente, datore di lavoro o lavoratore": 781.00."""
    result = terminate(Leaver(_ID, "IV", _HIRED), _ACT, _R)

    owed = decision(result, "notice_withheld_from_worker")
    assert owed.amount == Decimal("781.00")
