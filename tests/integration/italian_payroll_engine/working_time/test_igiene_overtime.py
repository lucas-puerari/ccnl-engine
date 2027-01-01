"""Igiene ambientale art. 19 c. 3: overtime by yearly tiers, day and night.

Daytime weekday overtime: 13% on the first 75 hours of the year, 20% on the
next 75, 33% beyond; daytime festivo 65%, night weekday 50%, night festivo
75%; on the retribuzione individuale oraria, the monthly over 169.  Level
C1 in March 2026, no seniority: 2148.77 / 169 = 12.71461... an hour.
10 hours at 70 earlier in the year: 5 x 1.13 + 5 x 1.20 = 11.65 hours,
x 12.71461 = 148.13.  10 hours at 145: 5 x 1.20 + 5 x 1.33 = 12.65,
160.84.  At night 4 hours: 4 x 1.50 = 6, 76.29; night festivo 4 x 1.75 =
7, 89.00; daytime festivo 4 x 1.65 = 6.6, 83.92.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.working_time.inputs import HolidayWorkKind, OvertimeKind
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")


_DAY = date(2026, 3, 10)


def _overtime(event: OvertimeEvent) -> tuple[Decimal, set[str]]:
    result = _run(event, ccnl=("igiene-ambientale-utilitalia", "C1"))
    (decision,) = (
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    )
    assert decision.amount is not None
    return decision.amount, {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("before", "amount"),
    [
        (Decimal(0), "143.68"),
        (Decimal(70), "148.13"),
        (Decimal(145), "160.84"),
        (Decimal(200), "169.10"),
        (Decimal(75), "152.58"),
    ],
)
def test_the_yearly_tiers(before: Decimal, amount: str) -> None:
    """13% to the 75th hour of the year, 20% to the 150th, 33% beyond."""
    event = OvertimeEvent(_DAY, Decimal(10), yearly_overtime_hours_before=before)
    paid, issues = _overtime(event)
    assert paid == Decimal(amount)
    assert "overtime_tier_not_applied" not in issues


def test_without_the_yearly_hours_the_first_tier_and_a_notice() -> None:
    """13%, the higher tiers noticed."""
    paid, issues = _overtime(OvertimeEvent(_DAY, Decimal(10)))
    assert paid == Decimal("143.68")
    assert "overtime_tier_not_applied" in issues


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.NIGHT, "76.29"),
        (OvertimeKind.HOLIDAY, "83.92"),
        (OvertimeKind.REST_DAY, "83.92"),
        (OvertimeKind.NIGHT_HOLIDAY, "89.00"),
    ],
)
def test_night_and_festivo(kind: OvertimeKind, amount: str) -> None:
    """50% at night, 65% on a festivo by day, 75% at night."""
    paid, _ = _overtime(OvertimeEvent(_DAY, Decimal(4), kind=kind))
    assert paid == Decimal(amount)


def test_ordinary_night_premium() -> None:
    """Art. 19 c. 12, 2022 p. 85 and consolidated p. 82: four hours at 33%.

    Already paid in the monthly salary: 2148.77 / 169 x 4 x .33 = 16.78 extra.
    """
    ccnl = ("igiene-ambientale-utilitalia", "C1")
    baseline = _run(ccnl=ccnl)
    worked = _run(NightShiftEvent(_DAY, hours=Decimal(4)), ccnl=ccnl)
    assert worked.period_gross - baseline.period_gross == Decimal("16.78")


def test_public_holiday_night_pay() -> None:
    """Art. 19 c. 7, consolidated p. 81: four holiday night hours at 75%.

    Pay the hours separately: 2148.77 / 169 x 4 x 1.75 = 89.00 extra.
    """
    ccnl = ("igiene-ambientale-utilitalia", "C1")
    event = HolidayWorkEvent(_DAY, hours=Decimal(4), kind=HolidayWorkKind.NIGHT_HOLIDAY)
    assert _run(event, ccnl=ccnl).period_gross - _run(
        ccnl=ccnl
    ).period_gross == Decimal("89.00")
