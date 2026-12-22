"""ANCE operai, the notice at the end of an apprenticeship.

Coordinated text of 2025: the annex on the apprenticeship (PDF p. 84) starts
the notice "dal medesimo termine" and sends its length to art. 32 (p. 35):
seven working days, ten over three years of service.

By hand, level 2 hired on 21 March 2023, training to 20 March 2026, act of
10 March: three years are not passed, seven working days of a week of five
from Saturday 21 to Tuesday 31 March; 90% of 1307.31 + 516.43 + 10.33 is
1650.67 with each element rounded, x 7 / 22 = 525.21.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.ccnl_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    terminate,
)

_END = date(2026, 3, 20)


@pytest.mark.parametrize(
    ("cause", "reason"),
    [
        (TerminationCause.DISMISSAL, "notice_indemnity_due"),
        (TerminationCause.RESIGNATION, "notice_withheld_from_worker"),
    ],
    ids=["dismissal", "resignation"],
)
def test_the_end_of_an_apprenticeship(cause: TerminationCause, reason: str) -> None:
    """The days run from the end of the training, not from the act."""
    leaver = Leaver(
        "edilizia-ance",
        "2",
        date(2023, 3, 21),
        WorkerCategory.OPERAIO,
        replace(apprentice_until(_END), track="standard"),
    )
    due = decision(terminate(leaver, date(2026, 3, 10), cause, ended=_END), reason)

    assert due.amount == Decimal("525.21")
    assert due.inputs["unworked_days"] == "7"
