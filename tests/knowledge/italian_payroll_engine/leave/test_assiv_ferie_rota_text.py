"""ASSIV 2013 art. 85 (PDF pp. 59-60): the ferie of a guard by its rota.

"25 giorni di lavoro quando si applica il sistema 5 + 1", 23 on 6+1+1 and 22 on
5+2.  A guard hired on 1 May 2026 accrues a twelfth in May.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Rota,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("rota", "annual"),
    [(Rota.FIVE_ONE, 25), (Rota.SIX_ONE_ONE, 23), (Rota.FIVE_TWO, 22)],
    ids=["5+1", "6+1+1", "5+2"],
)
def test_a_month_accrues_a_twelfth_of_the_rota(rota: Rota, annual: int) -> None:
    """Days of the year of the rota, over 12."""
    result = commercio_run(
        month=5,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 5, 1)),
        rota=rota,
    )
    (ferie,) = (
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.FERIE
    )

    assert ferie == Decimal(annual) / 12
