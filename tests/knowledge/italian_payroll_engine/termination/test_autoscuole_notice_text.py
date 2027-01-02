"""Autoscuole UNASCA: the notice indemnity at the death of the worker.

CCNL of 28 February 2023, art. 34 (p. 36): "Nel caso di morte del lavoratore le
indennità indicate agli artt. 32 e 33 saranno corrisposte secondo le
disposizioni previste dall'art. 2122 C.C.".  Art. 32 c. 1 (p. 34): two months
for a level 4.

Hired on 1 January 2020, died on 10 June 2026: 1509.81 and three increments of
16.01 = 1557.84; with the ratei of the 13th and 14th, 1557.84 x 14 / 12 x 2 =
3634.96.

Art. 32 cc. 1, 3 and 4 (p. 34): four months for the quadri, two for the others,
halved on the resignation of an impiegato; who leaves without it owes the pay of
the period.  Hired on 1 January 2025, gone on 10 June 2026 without increments,
the ratei of the 13th and 14th included (x 14 / 12): level 1 1236.50, level 3
1437.20, quadro 2066.16.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)


@pytest.mark.census("autoscuole-unasca")
def test_the_death_of_the_worker_owes_the_notice() -> None:
    """The indemnity of a dismissal, for the survivors."""
    worker = Leaver(
        "autoscuole-unasca", "4", date(2020, 1, 1), WorkerCategory.IMPIEGATO
    )
    result = terminate(worker, date(2026, 6, 10), TerminationCause.DEATH)
    assert decision(result, "notice_indemnity_due").amount == Decimal("3634.96")


_DISMISSAL = TerminationCause.DISMISSAL
_RESIGNATION = TerminationCause.RESIGNATION
_DUE, _OWED = "notice_indemnity_due", "notice_withheld_from_worker"


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "category", "cause", "reason", "amount"),
    [
        ("3", WorkerCategory.IMPIEGATO, _RESIGNATION, _OWED, "1676.73"),
        ("1", WorkerCategory.OPERAIO, _RESIGNATION, _OWED, "2885.17"),
        ("3", WorkerCategory.IMPIEGATO, _DISMISSAL, _DUE, "3353.47"),
        ("Q", WorkerCategory.QUADRO, _DISMISSAL, _DUE, "9642.08"),
        ("Q", WorkerCategory.QUADRO, _RESIGNATION, _OWED, "4821.04"),
    ],
    ids=[
        "impiegato-resigns-one-month",
        "operaio-resigns-two-months",
        "dismissal-two-months",
        "quadro-dismissal-four-months",
        "quadro-resigns-two-months",
    ],
)
def test_the_months_owed_without_notice(
    level: str,
    category: WorkerCategory,
    cause: TerminationCause,
    reason: str,
    amount: str,
) -> None:
    """Months of pay with the ratei.

    Art. 32 c. 3 halves the notice of an impiegato who resigns. The halved
    notice of a quadro is a DECLARED READING: L. 190/1985 art. 2 c. 3 applies
    the rules on impiegati to quadri unless stated otherwise.
    """
    worker = Leaver("autoscuole-unasca", level, date(2025, 1, 1), category)

    result = terminate(worker, date(2026, 6, 10), cause)

    assert decision(result, reason).amount == Decimal(amount)
