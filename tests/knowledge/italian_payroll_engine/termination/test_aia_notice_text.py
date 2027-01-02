"""Organizzazioni allevatori (AIA), art. 36 (CCNL of 2023, PDF pp. 39-40).

Dismissal, months for Area 1, 2, 3: "Fino a 5 anni" 3, 2, 2; "Oltre 5 anni e
fino a 10" 6, 4, 2; "Oltre 10 anni e fino a 15" 8, 6, 3; "Oltre 15 anni" 10,
8, 4.  Resignation "ridotti alla metà".  "I termini di preavviso decorrono
dalla metà o dalla fine di ciascun mese."

Level 2/3 hired in 2025, act of 10 March 2026: 2 months from 16 March to 15
May, none worked; 1,895.67 x 14 / 12 x 2 = 4,423.23.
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

_ID = "organizzazioni-allevatori-aia"
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_ACT = date(2026, 3, 10)


@pytest.mark.census("organizzazioni-allevatori-aia")
@pytest.mark.parametrize(
    ("hired", "areas"),
    [
        (date(2023, 1, 1), ("3", "2", "2")),
        (date(2018, 1, 1), ("6", "4", "2")),
        (date(2014, 1, 1), ("8", "6", "3")),
        (date(2008, 1, 1), ("10", "8", "4")),
    ],
    ids=["to-5", "to-10", "to-15", "over-15"],
)
def test_the_months_of_each_area_and_service(
    hired: date, areas: tuple[str, str, str]
) -> None:
    """A dismissal takes the whole term, a resignation half of it."""
    for level, months in zip(("1/2", "2/3", "3/1"), areas, strict=True):
        dismissed = decision(
            terminate(Leaver(_ID, level, hired), _ACT, _D), "notice_indemnity_due"
        )
        resigned = decision(
            terminate(Leaver(_ID, level, hired), _ACT, _R),
            "notice_withheld_from_worker",
        )
        assert dismissed.inputs["indemnity_months"] == Decimal(months)
        assert resigned.inputs["indemnity_months"] == Decimal(months) / 2


@pytest.mark.census("organizzazioni-allevatori-aia")
def test_the_indemnity_from_the_middle_of_the_month() -> None:
    """Two months of pay with the extra months."""
    due = decision(
        terminate(Leaver(_ID, "2/3", date(2025, 1, 1)), _ACT), "notice_indemnity_due"
    )

    assert due.amount == Decimal("4423.23")
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == "2026-05-15"
