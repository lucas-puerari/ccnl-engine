"""The runs that liquidate no rateo have nothing to say about them."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.extra_month.liquidation.services import settlement_issues
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

_CCNL = load_ccnl("commercio-confcommercio")


def _request(ended: date | None, run: PayrollRun) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=6),
        payment_date=date(2026, 6, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        run=run,
        employment_period=EmploymentPeriod(date(2026, 1, 1), ended),
    )


@pytest.mark.parametrize("ended", [None, date(2026, 7, 31)], ids=["open", "ends_later"])
def test_a_run_before_the_last_month_liquidates_nothing(ended: date | None) -> None:
    """No issue."""
    request = _request(ended, PayrollRun.regular(2026, 6))

    assert settlement_issues(request, _CCNL, ()) == ()


def test_an_adjustment_of_the_last_month_liquidates_nothing() -> None:
    """The regular run of the month pays the ratei."""
    run = PayrollRun(run_kind=RunKind.ADJUSTMENT, month=6, year=2026)

    assert settlement_issues(_request(date(2026, 6, 30), run), _CCNL, ()) == ()
