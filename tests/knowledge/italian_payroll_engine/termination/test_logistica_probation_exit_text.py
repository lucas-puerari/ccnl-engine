"""Logistica art. 5 cc. 5-6: the pay of an exit in the probation.

Testo unico of 25 September 2025 (PDF 99d743d09249), p. 16.  C. 5: a
resignation, or a dismissal "durante il primo mese" (two for the quadri and
level 1), pays "il solo periodo di servizio prestato".  C. 6: "Qualora il
licenziamento avvenga oltre i termini predetti, all'impiegato sarà corrisposta
la retribuzione fino alla metà o alla fine del mese in corso".

Level 3S in March 2026, 1,970.37 of minimo, 22 Mondays to Fridays.  An end on
Tuesday 10 is seven of them, 1,970.37 x 7/22 = 626.94; to the 15th they are
ten, 895.62; an end on the 17th pays the whole month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

_FEBRUARY, _MARCH = date(2026, 2, 1), date(2026, 3, 1)
_OFFICE, _MANUAL = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
_FIRED, _LEFT = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("category", "hired", "last", "cause", "paid"),
    [
        (_OFFICE, _FEBRUARY, 10, _FIRED, "895.62"),
        (_OFFICE, _FEBRUARY, 17, _FIRED, "1970.37"),
        (_MANUAL, _FEBRUARY, 10, _FIRED, "626.94"),
        (_OFFICE, _FEBRUARY, 10, _LEFT, "626.94"),
        (_OFFICE, _MARCH, 10, _FIRED, "626.94"),
    ],
    ids=["first-half", "second-half", "operaio", "resignation", "first-month"],
)
def test_an_exit_in_the_probation(
    category: WorkerCategory,
    hired: date,
    last: int,
    cause: TerminationCause,
    paid: str,
) -> None:
    """To the 15th or the end of the month for the impiegato dismissed."""
    result = terminate(
        Leaver(
            "logistica-trasporto-confetra",
            "3S",
            hired,
            category,
            legacy_section=False,
        ),
        date(2026, 3, last),
        cause,
        probation_until=date(2026, 4, 30),
    )
    (base,) = (i for i in result.pay_items if i.item_id.startswith("base_salary"))

    assert base.amount == Decimal(paid)
    assert "probation_exit_unknown" not in {i.code for i in result.issues}
