"""ANCE operai, the notice of art. 32 and the end of an apprenticeship.

Art. 32 (coordinated text of 2025, PDF p. 35): seven working days up to three
years of service, ten over, for every operaio.  By hand, dismissed on 13 March
2026 on a month of 22 working days: level 2, 1307.31 + 516.43 + 10.33 = 1834.07,
x 7 / 22 = 583.57 and x 10 / 22 = 833.67; the custodi and guardiani of the row b),
1208.48 + 512.87 + 10.33 = 1731.68: 550.99 and 787.13; of the row c), 1075.36 +
512.87 + 8.26 = 1596.49: 507.97 and 725.68.

Art. 24 n. 5 (p. 30): the pay of art. 32 adds to minimo, contingenza and indennità
territoriale "ogni altro compenso di carattere continuativo".  In Napoli an hour
at level 2 has 1.29 of indennità territoriale, 0.81 of mensa and 0.31 of trasporto,
which art. 33 lists as pay: 2.41 x 173 = 416.93: 2251.00 x 7 / 22 = 716.23.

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

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("edilizia-ance")

_END = date(2026, 3, 20)


@pytest.mark.parametrize(
    ("level", "hired", "days", "pay"),
    [
        ("2", 2025, "7", "583.57"),
        ("2", 2020, "10", "833.67"),
        ("D1", 2025, "7", "550.99"),
        ("D1", 2020, "10", "787.13"),
        ("D2", 2025, "7", "507.97"),
        ("D2", 2020, "10", "725.68"),
    ],
)
def test_the_notice_not_given(level: str, hired: int, days: str, pay: str) -> None:
    """Every level has the seven or ten working days, the discontinui too."""
    worker = Leaver("edilizia-ance", level, date(hired, 1, 5), WorkerCategory.OPERAIO)
    due = decision(terminate(worker, date(2026, 3, 13)), "notice_indemnity_due")
    assert (due.amount, due.inputs["unworked_days"]) == (Decimal(pay), days)


def test_the_notice_to_the_heirs() -> None:
    """Art. 34 (p. 36): owed at the death, art. 2122 c.c.: ten days, 833.67."""
    worker = Leaver("edilizia-ance", "2", date(2020, 1, 5), WorkerCategory.OPERAIO)
    result = terminate(worker, date(2026, 3, 13), TerminationCause.DEATH)
    assert decision(result, "notice_indemnity_due").amount == Decimal("833.67")


def test_the_notice_has_the_provincial_pay() -> None:
    """Art. 24 n. 5: the pay by the hour of the province is in the indemnity."""
    worker = Leaver(
        "edilizia-ance",
        "2",
        date(2025, 1, 5),
        WorkerCategory.OPERAIO,
        province="IT-NA",
    )
    due = decision(terminate(worker, date(2026, 3, 13)), "notice_indemnity_due")
    assert due.amount == Decimal("716.23")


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
