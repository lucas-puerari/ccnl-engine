"""Chimica, Lubrificanti e GPL: the further ferie of the 3x7 of 2002.

Chapter XVII, artt. 9-10 F (text of 19 July 2018, PDF p. 261): "Nei confronti del
personale addetto a lavorazioni in turni a ciclo continuo (3x7), in forza alla data
del 12 febbraio 2002, trovano applicazione le disposizioni in materia di ferie
aggiuntive di cui all'articolo 22 del CCNL Petrolio lubrificanti e GPL 23 luglio
1998".  That article, in the definitive text of 3 June 1994 (CNEL 4562), which the
renewal of 23 July 1998 (CNEL 4564) leaves as it was: "saranno riconosciute giornate
aggiuntive di riposo [...]: - oltre il 15° anno di servizio in turno: 1 giorno -
oltre il 22° anno di servizio in turno: 2 giorni".

They are on top of the 27 days past 18 years of service (art. 13, p. 58).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")


def _days(hired: date, *roles: str) -> Decimal:
    """Return the ferie days of a year of a level D on the 3x7.

    Returns:
        The twelfths a month adds to the balance.
    """
    result = month(
        9,
        "D",
        "lubrificanti",
        hired=hired,
        employment={
            "category": WorkerCategory.IMPIEGATO,
            "roles": frozenset({"turno_3x7", *roles}),
        },
    )
    balances = result.closing_state.accrual.leave.balances
    return sum(
        (b.accrued_twelfths for b in balances if b.bucket is LeaveBucket.FERIE),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("roles", "days"),
    [
        (("turno_3x7_oltre_15_anni",), 28),
        (("turno_3x7_oltre_22_anni",), 29),
        ((), 27),
    ],
    ids=["15-years", "22-years", "no-role"],
)
def test_the_further_ferie_of_the_long_shift(roles: tuple[str, ...], days: int) -> None:
    """Hired in January 2000."""
    assert _days(date(2000, 1, 1), *roles) == days


def test_a_worker_hired_before_1990_keeps_them() -> None:
    """The 27 days of the quadri and impiegati of 1990 leave the two days whole."""
    assert _days(date(1988, 1, 1), "turno_3x7_oltre_22_anni") == 29
