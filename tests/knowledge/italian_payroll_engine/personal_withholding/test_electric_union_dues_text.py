"""Electric industry Art. 8 b), p. 19: delegated dues on 14 payments."""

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

_AGREEMENT = "elettrico-elettricita-futura"
pytestmark = pytest.mark.census(_AGREEMENT)


def _fourteenth(amount: Decimal | None) -> PeriodResult:
    """Calculate an extra payment with or without a delegated fixed amount.

    Returns:
        The result for the fourteenth payment.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            ccnl_id=_AGREEMENT,
            level_code="B1",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 27),
            run=PayrollRun.fourteenth(year=2026, payment_month=6),
            union_dues_amount=amount,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def test_union_amount_on_fourteenth() -> None:
    """A union sets EUR 17.50 per payment: the fourteenth net falls by EUR 17.50."""
    amount = Decimal("17.50")
    plain = _fourteenth(None)
    delegated = _fourteenth(amount)
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - amount
    assert [d.amount for d in plain.decisions if d.capability == "union_dues"] == []
    assert [d.amount for d in delegated.decisions if d.capability == "union_dues"] == [
        amount
    ]
