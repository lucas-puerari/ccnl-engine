"""DMO art. 187: a fraction of month of 15 days or more accrues its twelfth.

Testo unico DMO, art. 145 c. 1 (twelfths of the 26 days of art. 142 per
month of service) and art. 187 c. 1: "computandosi come mese intero le
frazioni di mese superiori o uguali a 15 giorni".  Hired on 17 January 2026
the worker serves 15 days of January: 26 / 12 = 2.1667 days; hired on the
18th, 14 days: nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent


@pytest.mark.census("dmo-federdistribuzione")
@pytest.mark.parametrize(
    ("hired", "accrued"),
    [(date(2026, 1, 17), Decimal(26) / 12), (date(2026, 1, 18), Decimal(0))],
    ids=["fifteen-days", "fourteen-days"],
)
def test_the_january_fraction_of_a_hire(hired: date, accrued: Decimal) -> None:
    """Fifteen days of January accrue a twelfth of the ferie; fourteen do not."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="dmo-federdistribuzione",
                level_code="IV",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )
    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert ferie.accrued.quantize(Decimal("0.0001")) == accrued.quantize(
        Decimal("0.0001")
    )
