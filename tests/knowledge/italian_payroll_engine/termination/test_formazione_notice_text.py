"""Formazione professionale art. 56 c. 2: the notice of a resignation.

CCNL 2024-2027, PDF pp. 62 and 63: "in caso di dimissioni tale termine è
stabilito in 2 mesi per i dipendenti inquadrati dal I al IV livello compreso,
e in 3 mesi per i dipendenti inquadrati nei livelli superiori".  The pay of
the notice has the rateo of the 13th: level IV 1,975.16 x 13 / 12 x 2 =
4,279.51; level V 2,057.63 x 13 / 12 x 3 = 6,687.30; level IX 3,222.79 x
13 / 12 x 3 = 10,474.07.
Hired in 2025: no seniority increment in the pay yet.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("formazione-professionale")


@pytest.mark.parametrize(
    ("level", "months", "withheld"),
    [
        ("IV", "2", "4279.51"),
        ("V", "3", "6687.30"),
        ("IX", "3", "10474.07"),
    ],
)
def test_the_notice_of_a_resignation(level: str, months: str, withheld: str) -> None:
    """Two months up to level IV, three above it."""
    leaver = Leaver("formazione-professionale", level, date(2025, 3, 1))
    owed = decision(
        terminate(leaver, date(2026, 3, 16), TerminationCause.RESIGNATION),
        "notice_withheld_from_worker",
    )

    assert owed.inputs["indemnity_months"] == Decimal(months)
    assert owed.amount == Decimal(withheld)


def test_a_dismissal_takes_three_months_at_any_level() -> None:
    """Level IV, 1,975.16 x 13 / 12 x 3 = 6,419.27."""
    leaver = Leaver("formazione-professionale", "IV", date(2025, 3, 1))
    due = decision(terminate(leaver, date(2026, 3, 16)), "notice_indemnity_due")

    assert due.inputs["indemnity_months"] == Decimal(3)
    assert due.amount == Decimal("6419.27")
