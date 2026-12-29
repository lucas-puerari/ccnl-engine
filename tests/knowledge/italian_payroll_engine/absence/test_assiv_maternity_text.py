"""2023 replacement p. 40: five months of maternity with a net-pay guarantee.

At level 4 in April 2026 the pay is EUR 1,468.88. INPS pays 80% of
1,468.88 x 14 / 12 = EUR 1,370.95 for thirty days. This is already
more than the normal pay net of a 9.19% worker contribution
(EUR 1,333.89), so the employer owes no ordinary net top-up. But 6 and
25 April are listed holidays: each receives the extra share of the full
daily quota (1,468.88 / 26 minus 1,370.95 / 30 = EUR 10.80), EUR 21.60.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _maternity_month() -> PeriodResult:
    """Return the signed maternity month with two named April holidays.

    Returns:
        The April 2026 payroll including INPS and employer integration.
    """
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
    return result


def test_a_month_of_compulsory_maternity_with_inps_above_net_pay() -> None:
    """The INPS indemnity is advanced with the two holiday top-ups."""
    amounts = {
        item.item_id.rsplit("_", 1)[-1]: item.amount
        for item in _maternity_month().pay_items
    }
    assert amounts["inps"] == Decimal("1370.95")
    # 6 and 25 April: each listed holiday reaches 1,468.88 / 26 =
    # 56.495..., less INPS daily 1,370.95 / 30 = 45.698...,
    # so the employer adds 10.80 per holiday, EUR 21.60 altogether.
    assert amounts["intg"] == Decimal("21.60")


def test_a_month_with_two_maternity_holidays_has_the_daily_top_up() -> None:
    """2023 p. 41: 6 and 25 April 2026 each reach a full daily quota."""
    supplements = [
        item.amount
        for item in _maternity_month().pay_items
        if item.item_id.endswith("_intg")
    ]
    assert supplements == [Decimal("21.60")]
