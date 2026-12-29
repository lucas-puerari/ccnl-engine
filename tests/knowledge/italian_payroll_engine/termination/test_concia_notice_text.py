"""The notice of the quadri and the directive impiegati of the concia industry.

Art. 83 c) of the text of 21 January 2021 (PDF p. 88), levels A, B1 and B2:
2, 3 and 4 months of dismissal notice up to 5 years, up to 10 and beyond; "In
caso di dimissioni i termini di cui sopra sono ridotti alla metà".  The
notice starts "dalla metà o dalla fine di ciascun mese".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_ACT = date(2026, 3, 16)
_LEVELS = [
    ("A", WorkerCategory.QUADRO),
    ("B1", WorkerCategory.IMPIEGATO),
    ("B2", WorkerCategory.IMPIEGATO),
]


@pytest.mark.parametrize(("level", "category"), _LEVELS)
@pytest.mark.parametrize(
    ("hired", "dismissal", "resignation"),
    [(2023, "2", "1"), (2019, "3", "1.5"), (2012, "4", "2")],
)
def test_a_resignation_owes_half_of_the_dismissal(
    level: str, category: WorkerCategory, hired: int, dismissal: str, resignation: str
) -> None:
    """The months of pay of the indemnity, by years of service."""
    leaver = Leaver("concia-unic", level, date(hired, 3, 1), category)
    due = decision(terminate(leaver, _ACT), "notice_indemnity_due")
    owed = decision(
        terminate(leaver, _ACT, TerminationCause.RESIGNATION),
        "notice_withheld_from_worker",
    )

    assert due.inputs["indemnity_months"] == Decimal(dismissal)
    assert owed.inputs["indemnity_months"] == Decimal(resignation)


def test_the_month_and_a_half_is_withheld() -> None:
    """Level B1 after seven years: 3,017.38 with the rateo of the 13th, x 1.5."""
    leaver = Leaver("concia-unic", "B1", date(2019, 3, 1), WorkerCategory.IMPIEGATO)
    owed = decision(
        terminate(leaver, _ACT, TerminationCause.RESIGNATION),
        "notice_withheld_from_worker",
    )

    assert owed.amount == Decimal("4526.06")
    assert owed.inputs["unworked_days"] == "45"
