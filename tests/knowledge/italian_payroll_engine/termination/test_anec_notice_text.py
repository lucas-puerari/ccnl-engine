"""Esercizi cinematografici art. 48 B: the notice of the operai.

CCNL 2023-2026, PDF pp. 41 and 42: level 1 (mono and multisala) and level A
(multiplex), "15 giorni calendario", whatever the service; "I termini di
disdetta decorrono dalla metà e dalla fine di ciascun mese".  Level 1 and A,
1,186.72 a month of 14: 1,186.72 x 14 / 12 x 15 / 30 = 692.25.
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

pytestmark = pytest.mark.census("esercizi-cinematografici-anec")


@pytest.mark.parametrize("level", ["1", "A"])
def test_the_operai_owe_fifteen_days(level: str) -> None:
    """A resignation without notice after one year of service."""
    leaver = Leaver(
        "esercizi-cinematografici-anec",
        level,
        date(2025, 3, 1),
        WorkerCategory.OPERAIO,
    )
    owed = decision(
        terminate(leaver, date(2026, 3, 16), TerminationCause.RESIGNATION),
        "notice_withheld_from_worker",
    )

    assert owed.inputs["unworked_days"] == "15"
    assert owed.amount == Decimal("692.25")
