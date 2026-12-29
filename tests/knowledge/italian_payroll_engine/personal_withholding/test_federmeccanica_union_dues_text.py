"""Federmeccanica 22 November 2025, Section two art. 7 (p. 36): the union dues.

"1% del minimo tabellare in vigore nel mese di giugno di ciascun anno, per
tredici mensilità all'anno", "avrà decorrenza dal successivo mese di luglio".

C3 of 2026, a delegation from January.  Minimo of June 2025: 2,158.26, so the
payslips until June 2026 withhold 21.58, that of June itself included, which
already pays the new minimo.  Minimo of June 2026: 2,211.43, so 22.11 from
July and on the thirteenth.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _dues(run: PayrollRun, month: int) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(60)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            union_dues_from=date(2026, 1, 1),
            run=run,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("union_dues")),
        Decimal(0),
    )


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize(
    ("run", "month", "amount"),
    [
        pytest.param(PayrollRun.regular(2026, 6), 6, "21.58", id="june"),
        pytest.param(PayrollRun.regular(2026, 7), 7, "22.11", id="july"),
        pytest.param(PayrollRun.thirteenth(2026, 12), 12, "22.11", id="thirteenth"),
    ],
)
def test_the_dues(run: PayrollRun, month: int, amount: str) -> None:
    """1% of the June minimo, from July to the next June."""
    assert _dues(run, month) == Decimal(amount)
