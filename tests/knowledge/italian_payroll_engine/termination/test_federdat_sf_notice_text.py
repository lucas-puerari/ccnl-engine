"""FEDERDAT fiduciary services: art. 164 of 9 July 2026 and art. 147 of 2023.

PDF p. 80 of each text: "giorni quindici di calendario per il personale
inquadrato ai livelli C, D, E [2023: C, D, E ed F]; giorni trenta [...] al
livello B; giorni quaranta [...] al livello A", from the middle or the end
of the month, owed by "il recedente, datore di lavoro o lavoratore".

By hand, an act of 10 March 2026 starts the notice on the 16th:

- level A: 1586.72 x 13 / 12 = 1718.9467 a month, x 40 / 30 = 2291.93, to
  24 April;
- level B: 1442.84 x 13 / 12 = 1563.0767, x 30 / 30 = 1563.08, to 14 April;
- level F: 865.68 x 13 / 12 = 937.82, x 15 / 30 = 468.91, to 30 March.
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

_ID = "vigilanza-privata-federdat-sf"
_BOTH = (TerminationCause.DISMISSAL, TerminationCause.RESIGNATION)


@pytest.mark.census("vigilanza-privata-federdat-sf")
@pytest.mark.parametrize("cause", _BOTH, ids=["dismissal", "resignation"])
@pytest.mark.parametrize("months", [1, 200])
def test_the_days_of_every_level(cause: TerminationCause, months: int) -> None:
    """The same calendar days at any service, for either party."""
    got = {lv: length(_ID, lv, months, cause=cause) for lv in "ABCDEF"}

    assert got == {
        "A": (0, 40),
        "B": (0, 30),
        **dict.fromkeys("CDEF", (0, 15)),
    }


@pytest.mark.census("vigilanza-privata-federdat-sf")
@pytest.mark.parametrize(
    ("level", "amount", "last"),
    [
        ("A", "2291.93", "2026-04-24"),
        ("B", "1563.08", "2026-04-14"),
        ("F", "468.91", "2026-03-30"),
    ],
)
def test_the_indemnity_of_a_dismissal(level: str, amount: str, last: str) -> None:
    """The whole notice unworked, from the 16th."""
    due = decision(
        terminate(Leaver(_ID, level, date(2025, 9, 1)), date(2026, 3, 10)),
        "notice_indemnity_due",
    )

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == last


@pytest.mark.census("vigilanza-privata-federdat-sf")
def test_the_worker_who_resigns_owes_the_same() -> None:
    """Level A: the forty days, 2291.93, withheld from the last pay."""
    owed = decision(
        terminate(
            Leaver(_ID, "A", date(2025, 9, 1)),
            date(2026, 3, 10),
            TerminationCause.RESIGNATION,
        ),
        "notice_withheld_from_worker",
    )

    assert owed.amount == Decimal("2291.93")
