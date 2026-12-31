"""Ordinary and reduced weeks and the payment of standby turns."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.working_time.inputs import NightShiftEvent
from italian_payroll_engine.working_time.standby.inputs import StandbyEvent, StandbyKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_LEVEL = "ASSISTENTI"
_DAY = date(2026, 3, 10)


def test_normal_work_week_has_36_hours() -> None:
    """c84769 art. 17(1) p. 24 supplies 36 hours, not the general 40."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    normal = rules.time_supplements.normal_week
    assert normal is not None
    assert normal.hours_at(_LEVEL, _DAY) == Decimal(36)


@pytest.mark.parametrize(
    ("hours", "divisor", "amount"),
    [
        pytest.param(36, 156, "18.82", id="ordinary"),
        pytest.param(35, 151, "19.44", id="reduced"),
    ],
)
def test_night_pay_uses_the_full_time_week_divisor(
    hours: int, divisor: int, amount: str
) -> None:
    """c209278 art. 29(3) p. 46, c84769 arts. 18(1), 21(4) pp. 26, 29.

    March: 1834.56 / 156 x 8 x .20 = 18.82; over 151 = 19.44.
    """
    week = WeeklyHours(Decimal(hours))
    result = commercio_run(
        NightShiftEvent(_DAY, hours=Decimal(8)),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        weekly_hours=week,
        full_time_weekly_hours=week,
    )
    (decision,) = [
        d for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    ]
    assert decision.inputs["hourly_divisor"] == Decimal(divisor)
    assert decision.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("hours", "amount"),
    [pytest.param(12, "10.00", id="full"), pytest.param(4, "3.67", id="short")],
)
def test_standby_pays_only_available_hours(hours: int, amount: str) -> None:
    """c84769 art. 20(6) p. 28: EUR 10 full or 10 x 4/12 x 1.10 = 3.67."""
    result = commercio_run(
        StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(hours)),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
    )
    assert [i.amount for i in result.pay_items if i.kind == "standby_earning"] == [
        Decimal(amount)
    ]
