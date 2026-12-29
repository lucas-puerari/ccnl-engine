"""Hand oracle for the weekly overtime tiers of Tessile PMI art. 40.

"prime 5 ore settimanali 35% / ore successive 45%" on a 40-hour week: the
tier changes at 45 hours worked in the week.  March 2026, level 3: minimo
1871.14 / 173 = 10.8158 an hour.  Four hours from the 43rd: two at 35% and
two at 45%, 4 x 10.8158 x 1.40 = 60.57.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.event_kinds import OvertimeKind


def _overtime(before: str, hours: str) -> Decimal | None:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-pmi-uniontessile",
            level_code="3",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(
                OvertimeEvent(
                    date(2026, 3, 12),
                    Decimal(hours),
                    kind=OvertimeKind.WEEKDAY,
                    weekly_hours_before=Decimal(before),
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return next(
        d.amount
        for d in result.decisions
        if d.capability == "overtime" and d.reason_code == "ccnl_overtime_band_applied"
    )


@pytest.mark.parametrize(
    ("before", "hours", "amount"),
    [
        # 40 to 45: the first five hours at 35%, 5 x 10.8158 x 1.35.
        ("40", "5", "73.01"),
        # 43 to 47: two at 35%, two at 45%.
        ("43", "4", "60.57"),
        # 45 to 47: both at 45%, 2 x 10.8158 x 1.45.
        ("45", "2", "31.37"),
    ],
)
def test_weekly_tiers(before: str, hours: str, amount: str) -> None:
    """The 45% tier starts after 45 hours of the week, not after 5."""
    assert _overtime(before, hours) == Decimal(amount)
