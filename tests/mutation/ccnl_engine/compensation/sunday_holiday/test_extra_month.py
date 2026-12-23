"""A holiday quota is paid with the monthly pay, never on an extra month.

Logistica art. 60 c. 2: a holiday on a Saturday or a Sunday pays one
twenty-second of the monthly pay "in aggiunta alla retribuzione mensile".
26 December 2026 is a Saturday: the regular run of December pays the
quota, the tredicesima of the same month does not pay it again.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.models import PayrollRun
from ccnl_engine.run.types import PeriodId, RunKind


def _holiday_quota(kind: RunKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=12),
            payment_date=date(2026, 12, 16),
            ccnl_id="logistica-trasporto-confetra",
            roles=frozenset(),
            level_code="3S",
            opening_state=PeriodState.zero(),
            run=PayrollRun(run_kind=kind, month=12, year=2026),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    quotas = (i.amount for i in result.pay_items if i.item_id.startswith("sunday_"))
    return sum(quotas, Decimal(0))


@pytest.mark.parametrize(
    ("kind", "quota"),
    [
        (RunKind.REGULAR, Decimal("90.93")),
        (RunKind.THIRTEENTH, Decimal(0)),
        (RunKind.FOURTEENTH, Decimal(0)),
    ],
)
def test_only_the_monthly_run_pays_the_holiday(kind: RunKind, quota: Decimal) -> None:
    """3S: 2,000.37 over 22 on the regular run, nothing on an extra month."""
    assert _holiday_quota(kind) == quota
