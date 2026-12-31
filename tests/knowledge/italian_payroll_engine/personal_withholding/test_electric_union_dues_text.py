"""Delegated fixed amounts in the electric and rubber industries."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_ELECTRIC = "elettrico-elettricita-futura"
_RUBBER = "gomma-plastica-federazione-gomma-plastica"


def _calculate(
    agreement: str, level: str, amount: Decimal | None, run: PayrollRun | None
) -> PeriodResult:
    """Calculate an extra payment with or without a delegated fixed amount.

    Returns:
        The result for the chosen payment.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            ccnl_id=agreement,
            level_code=level,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 27),
            run=run,
            union_dues_amount=amount,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.census("elettrico-elettricita-futura")
def test_union_amount_on_fourteenth() -> None:
    """Art. 8 b): a union sets EUR 17.50, so the fourteenth net falls by EUR 17.50."""
    amount = Decimal("17.50")
    run = PayrollRun.fourteenth(year=2026, payment_month=6)
    plain = _calculate(_ELECTRIC, "B1", None, run)
    delegated = _calculate(_ELECTRIC, "B1", amount, run)
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - amount
    assert [d.amount for d in plain.decisions if d.capability == "union_dues"] == []
    assert [d.amount for d in delegated.decisions if d.capability == "union_dues"] == [
        amount
    ]


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_rubber_dues_paid_monthly() -> None:
    """Art. 65: a 1% delegation on EUR 1,800 yields a monthly EUR 18 deduction."""
    amount = Decimal(18)
    plain = _calculate(_RUBBER, "G", None, None)
    delegated = _calculate(_RUBBER, "G", amount, None)
    extra = _calculate(
        _RUBBER, "G", amount, PayrollRun.thirteenth(year=2026, payment_month=6)
    )
    assert delegated.period_net == plain.period_net - amount
    assert not any(d.capability == "union_dues" for d in extra.decisions)
