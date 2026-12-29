"""2023 replacement p. 28: ninety INPS days, then ninety at seventy percent.

Level 4 in April 2026: EUR 1468.88 monthly; five days deduct
1468.88 x 5 / 26 = EUR 282.48. The further days pay 70% = EUR 197.74.
The INPS daily base includes extra months: 1468.88 x 14 / 12 / 30;
five days are EUR 285.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import GenderViolenceLeaveEvent, InpsSicknessBase
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("before", "payer", "amount"),
    [
        ("0", "maternity_item", Decimal("285.62")),
        ("90", "absence_integration_item", Decimal("197.74")),
    ],
)
def test_the_two_ninety_day_spans(before: str, payer: str, amount: Decimal) -> None:
    """The extension is paid at seventy percent, not the INPS rate."""
    days = tuple(date(2026, 4, n) for n in (1, 2, 3, 6, 7))
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                GenderViolenceLeaveEvent(
                    days=days,
                    days_taken_before=Decimal(before),
                    violence_base_pay=InpsSicknessBase(Decimal("1468.88"), Decimal(0)),
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert [i.amount for i in result.pay_items if i.kind == payer] == [amount]
