"""2013 Art. 59, signed PDF p. 49: 20% on all the hours of the shift moved.

Level 4 in April 2026: normal pay EUR 1,468.88, hourly divisor 173.
Four hours of an agreed part-time schedule moved with ten days notice cost
1,468.88 / 173 x 4 x 20% = EUR 6.79 in addition to the monthly pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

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
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_four_shifted_hours_receive_twenty_percent_of_normal_hour() -> None:
    """The monthly pay already includes the four ordinary hours."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            events=(
                OvertimeEvent(
                    date(2026, 4, 8),
                    Decimal(4),
                    kind=OvertimeKind("elastica_collocazione"),
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("6.79")
