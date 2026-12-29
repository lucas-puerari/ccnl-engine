"""AIA art. 21, the ferie by the working days of the week (p. 25).

Signed CCNL of 14 November 2023: "ventisei giorni feriali lavorativi, in
caso di orario di lavoro distribuito su sei giorni, e di ventidue giorni
[...] su cinque giorni", increased by the suppressed religious holidays "per
un totale complessivo di trenta giorni di ferie con orario di lavoro di sei
giorni e di ventisei giorni di ferie con orario di lavoro di cinque giorni".
Without a stated week the five-day 26 applies.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("organizzazioni-allevatori-aia")


@pytest.mark.parametrize(
    ("days", "ferie"),
    [(None, "26"), (5, "26"), (6, "30")],
    ids=["unstated", "five-days", "six-days"],
)
def test_the_ferie_of_the_week(days: int | None, ferie: str) -> None:
    """30 days on a six-day week, 26 on a five-day one."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="organizzazioni-allevatori-aia",
            level_code="2/3",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            full_time_week_days=days,
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (balance,) = [
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    ]
    assert balance.accrued_twelfths == Decimal(ferie)
