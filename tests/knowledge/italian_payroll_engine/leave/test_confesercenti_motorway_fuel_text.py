"""Confesercenti art. 133 (text of 2026, p. 109): motorway fuel stations.

"l'orario di lavoro è fissato in 40 ore settimanali.  Tale orario settimanale si
realizza attraverso l'assorbimento di 24 ore di permesso retribuito di cui al
terzo comma dell'art. 161": the 56 hours fall to 32, the 72 of a firm of more than
fifteen employees to 48, 2.67 and 4 hours a month.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("subsector", "headcount", "rol"),
    [
        ("distribuzione_carburanti_autostradale", 15, "2.67"),
        ("distribuzione_carburanti_autostradale", 16, "4.00"),
        (None, 16, "6.00"),
    ],
    ids=["motorway-15", "motorway-16", "other-16"],
)
def test_the_week_absorbs_24_hours(
    subsector: str | None, headcount: int, rol: str
) -> None:
    """The hours of the abolished holidays stay."""
    result = commercio_run(
        employer=EmployerProfile(headcount=Headcount(headcount), subsector=subsector),
        ccnl_id="terziario-confesercenti",
        level_code="IV",
    )
    accrued = {
        b.bucket.value: Decimal(b.accrued).quantize(Decimal("0.01"))
        for b in result.leave_balances
    }

    assert accrued["rol"] == Decimal(rol)
    assert accrued["ex_festivita"] == Decimal("2.67")
