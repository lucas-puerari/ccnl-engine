"""Unionmeccanica-Confapi art. 58 bis: the child sickness days paid in part.

Eight hours at EUR 12.00 deduct 96.00; of reason child_sickness they
deduct 48.00 in March 2027 (50% paid); in December 2026, before the
clause, the full 96.00.  From 2028 the share is 80%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize(
    ("year", "month", "deducted"),
    [(2026, 12, "96.00"), (2027, 3, "48.00")],
)
def test_the_deduction_of_eight_hours(year: int, month: int, deducted: str) -> None:
    """Eight hours at 12.00 less the paid share."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(30)),
            period_id=PeriodId(year=year, month=month),
            payment_date=date(year, month, 27),
            ccnl_id="metalmeccanico-confapi",
            level_code="4",
            opening_state=PeriodState.zero(),
            events=(
                AbsenceEvent(
                    date(year, month, 10),
                    Decimal(8),
                    Decimal("12.00"),
                    reason="child_sickness",
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (item,) = (i for i in result.pay_items if i.kind == "absence_deduction")
    assert item.amount == Decimal(deducted)
