"""Chimica art. 8 E-G and art. 9 punti 1, 9, 11 on the hourly base of E2.

March 2026, E2: 1981.14 / 175 = 11.3208 an hour.  The multi-period hours
beyond the 8th or on Saturday are already paid: 10% only; the premio
presenza pays 30% on the first 120 hours beyond 2,024, premium only; the
excess hours 5%; a rested hour keeps the whole premium (art. 8 E 2).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.event.facade import OvertimeEvent
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.inputs import OvertimeKind

_DAY = date(2026, 3, 10)


def _gross(event: OvertimeEvent) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code="E2",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (item,) = (i for i in result.pay_items if i.kind == "overtime_earning")
    return item.amount


@pytest.mark.parametrize(
    ("kind", "hours", "amount"),
    [
        (OvertimeKind.MULTIWEEK, "4", "4.53"),  # 4 x 11.3208 x 10%
        (OvertimeKind.MULTIWEEK_SATURDAY, "8", "9.06"),  # 8 x 11.3208 x 10%
    ],
)
def test_the_multi_period_hours_take_the_premium_only(
    kind: OvertimeKind, hours: str, amount: str
) -> None:
    """Point 9: 10% beyond the 8th hour or on Saturday."""
    event = OvertimeEvent(_DAY, Decimal(hours), kind=kind)
    assert _gross(event) == Decimal(amount)


@pytest.mark.parametrize(
    ("hours", "before", "amount"),
    [
        ("16", "0", "54.34"),  # 16 x 11.3208 x 30%
        ("16", "110", "33.96"),  # 10 x 30%, 6 beyond the 120th at 0
    ],
)
def test_the_premio_presenza_stops_at_120_hours(
    hours: str, before: str, amount: str
) -> None:
    """Point 11: 30% on the first 120 hours of presence beyond 2,024."""
    event = OvertimeEvent(
        _DAY,
        Decimal(hours),
        kind=OvertimeKind.ANNUAL_PRESENCE,
        yearly_overtime_hours_before=Decimal(before),
    )
    assert _gross(event) == Decimal(amount)


def test_the_excess_hours_take_five_percent() -> None:
    """Point 1: 2 x 11.3208 x 1.05."""
    event = OvertimeEvent(_DAY, Decimal(2), weekly_hours_before=Decimal("37.75"))
    assert _gross(event) == Decimal("23.77")


def test_a_rested_hour_keeps_the_whole_premium() -> None:
    """Art. 8 E 2: the premium in the month, the hour to the conto ore."""
    event = OvertimeEvent(
        _DAY, Decimal(2), weekly_hours_before=Decimal("37.75"), banked=True
    )
    assert _gross(event) == Decimal("1.13")  # 2 x 11.3208 x 5%
