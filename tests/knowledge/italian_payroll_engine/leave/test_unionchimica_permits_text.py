"""Chimica affini PMI, art. 12: the permits of a year by shift (2009, pp. 116-117).

A1: the average week of 37 hours and 30 minutes comes "con assorbimento totale della
riduzione di orario prevista dai precedenti CCNL, della ex festività civile": no hour
of permit by day.  A2, shifts 3x5 and 3x6: "Tali lavoratori matureranno numero sedici
ore di ulteriore riduzione".  A3, the 3x7 and the 2x7: the 30 days are rests of the
shift plan, "senza operare conguagli individuali".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(
    ("role", "hours"),
    [(None, 0), ("turno_semicontinuo", 16), ("turno_3x7", 0), ("turno_2x7", 0)],
    ids=["day", "3x5-3x6", "3x7", "2x7"],
)
def test_the_permits_of_a_year(
    role: str | None, hours: int, category: WorkerCategory
) -> None:
    """Twelfths of the year a month adds; the ferie stay twenty days."""
    month = run(
        9,
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        category=category,
        hired=date(2026, 1, 1),
        roles=frozenset() if role is None else frozenset({role}),
    )
    accrued = {
        b.bucket: b.accrued_twelfths for b in month.closing_state.accrual.leave.balances
    }

    assert accrued == {
        LeaveBucket.ROL: Decimal(hours),
        LeaveBucket.FERIE: Decimal(20),
    }
