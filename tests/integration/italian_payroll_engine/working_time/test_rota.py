"""FEDERDAT art. 89: the ferie of a guard by rota (25, 23 or 22 days).

"25 giorni di lavoro quando si applica il sistema 5 + 1 [...] 23 giorni di
lavoro quando si applica il sistema 6 + 1 + 1 [...] 22 giorni di lavoro
quando si applica il sistema 5 + 2" (CCNL 9 luglio 2026, p. 45).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_GPG = "vigilanza-privata-federdat-gpg"


@pytest.mark.census("vigilanza-privata-federdat-gpg")
@pytest.mark.parametrize(
    ("rota", "twelfths"),
    [
        (None, "25"),
        (Rota.FIVE_ONE, "25"),
        (Rota.SIX_ONE_ONE, "23"),
        (Rota.FIVE_TWO, "22"),
    ],
)
def test_a_month_accrues_a_twelfth_of_the_rota(
    rota: Rota | None, twelfths: str
) -> None:
    """Art. 89: one month earns 25/12, 23/12 or 22/12 days (25, 23 or 22 twelfths)."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_GPG,
            level_code="IV",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            rota=rota,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (ferie,) = [
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    ]

    assert ferie.accrued_twelfths == Decimal(twelfths)
