"""2023 replacement p. 40: five months of maternity with a net-pay guarantee.

At level 4 in April 2026 the pay is EUR 1,468.88. INPS pays 80% of
1,468.88 x 14 / 12 = EUR 1,370.95 for thirty days. This is already
more than the normal pay net of a 9.19% worker contribution
(EUR 1,333.89), so the employer owes no additional top-up this month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.events import MaternityLeaveEvent
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_month_of_compulsory_maternity_with_inps_above_net_pay() -> None:
    """The INPS indemnity is advanced, but there is no negative top-up."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(MaternityLeaveEvent(date(2026, 4, 1), date(2026, 8, 31)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    amounts = {
        item.item_id.rsplit("_", 1)[-1]: item.amount for item in result.pay_items
    }
    assert amounts["inps"] == Decimal("1370.95")
    assert amounts.get("intg", Decimal(0)) == 0
