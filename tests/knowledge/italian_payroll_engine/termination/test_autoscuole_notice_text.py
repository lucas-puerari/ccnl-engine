"""Autoscuole UNASCA: the notice indemnity at the death of the worker.

CCNL of 28 February 2023, art. 34 (p. 36): "Nel caso di morte del lavoratore le
indennità indicate agli artt. 32 e 33 saranno corrisposte secondo le
disposizioni previste dall'art. 2122 C.C.".  Art. 32 c. 1 (p. 34): two months
for a level 4.

Hired on 1 January 2020, died on 10 June 2026: 1509.81 and three increments of
16.01 = 1557.84; with the ratei of the 13th and 14th, 1557.84 x 14 / 12 x 2 =
3634.96.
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


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("cause", "reason", "amount"),
    [
        (TerminationCause.DISMISSAL, "notice_indemnity_due", "9642.08"),
        (TerminationCause.RESIGNATION, "notice_withheld_from_worker", "4821.04"),
    ],
    ids=["dismissal", "resignation"],
)
def test_the_quadro_notice_is_halved_on_resignation_under_the_declared_reading(
    cause: TerminationCause, reason: str, amount: str
) -> None:
    """Art. 32 c. 3 names impiegati only; L. 190/1985 art. 2 c. 3 extends it.

    June 2026: 1,577.20 + 452.81 + 10.33 + 25.82 = 2,066.16;
    x 14 / 12 gives 2,410.52 per month, for four or two months.
    """
    worker = Leaver("autoscuole-unasca", "Q", date(2026, 1, 1), WorkerCategory.QUADRO)

    assert decision(terminate(worker, date(2026, 6, 16), cause), reason).amount == (
        Decimal(amount)
    )
