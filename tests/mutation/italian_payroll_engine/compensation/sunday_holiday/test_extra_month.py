"""A holiday quota is paid with the monthly pay, never on an extra month.

Logistica art. 60 c. 2: a holiday on a Saturday or a Sunday pays one
twenty-second of the monthly pay "in aggiunta alla retribuzione mensile".
26 December 2026 is a Saturday: the regular run of December pays the
quota, the tredicesima of the same month does not pay it again.  The
quattordicesima of Logistica is of June, a month without such a holiday: that of
Alimentari PMI, whose text names no months, is run in November 2026, when All
Saints is a Sunday the month pays.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId, RunKind


def _holiday_quota(
    kind: RunKind,
    month: int = 12,
    ccnl_id: str = "logistica-trasporto-confetra",
    level: str = "3S",
) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 16),
            ccnl_id=ccnl_id,
            roles=frozenset(),
            level_code=level,
            opening_state=PeriodState.zero(),
            run=PayrollRun(run_kind=kind, month=month, year=2026),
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
    ],
)
def test_only_the_monthly_run_pays_the_holiday(kind: RunKind, quota: Decimal) -> None:
    """3S: 2,000.37 over 22 on the regular run, nothing on an extra month."""
    assert _holiday_quota(kind) == quota


def test_the_fourteenth_does_not_pay_the_holiday_of_its_month() -> None:
    """The monthly pay of November has the Sunday holiday, the 14th has not."""
    worker = (11, "alimentari-pmi-unionalimentari", "3")

    assert _holiday_quota(RunKind.REGULAR, *worker) > 0
    assert _holiday_quota(RunKind.FOURTEENTH, *worker) == 0
