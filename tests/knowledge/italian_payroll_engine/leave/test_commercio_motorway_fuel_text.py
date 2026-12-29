"""Commercio Confcommercio art. 133, the permits of a motorway fuel station.

"Per i dipendenti da gestori di impianti di distribuzione di carburante
esclusivamente autostradali l'orario di lavoro è fissato in 40 ore
settimanali.  Tale orario settimanale si realizza attraverso l'assorbimento
di 24 ore di permesso retribuito di cui al terzo comma dell'art. 161" (2026
text, PDF pp. 170-171).  The 56 hours of the third paragraph fall to 32, the
72 of a firm of more than fifteen employees to 48: 2.67 and 4 hours a month.
The 32 hours of the abolished holidays, of the first paragraph, stay.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("subsector", "headcount", "rol"),
    [
        ("distribuzione_carburanti_autostradale", 15, "2.67"),
        ("distribuzione_carburanti_autostradale", 16, "4.00"),
        (None, 15, "4.67"),
        (None, 16, "6.00"),
    ],
    ids=["motorway-15", "motorway-16", "other-15", "other-16"],
)
def test_the_week_absorbs_24_hours_of_permits(
    subsector: str | None, headcount: int, rol: str
) -> None:
    """A twelfth of 32 or 48 hours; of 56 or 72 for another employer."""
    result = commercio_run(
        employer=EmployerProfile(headcount=Headcount(headcount), subsector=subsector)
    )
    accrued = {
        b.bucket.value: Decimal(b.accrued).quantize(Decimal("0.01"))
        for b in result.leave_balances
    }

    assert accrued["rol"] == Decimal(rol)
    assert accrued["ex_festivita"] == Decimal("2.67")
