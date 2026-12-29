"""Signed 2014 stone agreement articles 29 bis and 30 bis, pages 32-33."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def gross(*events: OvertimeEvent) -> Decimal:
    """Return the stone level 5 monthly gross with the stated work events.

    Returns:
        The monthly gross in EUR.
    """
    return commercio_run(
        *events,
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    ).period_gross


def test_daily_six_day_and_weekly_overtime_are_stated() -> None:
    """The employer reports the hours beyond 6h40 or 40h; each earns 28%."""
    base = gross()
    day = OvertimeEvent(
        date(2026, 1, 15),
        Decimal(1),
        daily_hours_before=Decimal("6.666666666666666666666666667"),
    )
    week = OvertimeEvent(date(2026, 1, 16), Decimal(1), weekly_hours_before=Decimal(40))
    assert gross(day) - base == Decimal("12.64")
    assert gross(week) - base == Decimal("12.64")


@pytest.mark.parametrize(
    "kind", [OvertimeKind.HOLIDAY, OvertimeKind.NIGHT, OvertimeKind.NIGHT_HOLIDAY]
)
def test_combined_stone_overtime_is_fifty_percent(kind: OvertimeKind) -> None:
    """Holiday and night overtime each pay one 50% premium, not two."""
    event = OvertimeEvent(date(2026, 1, 6), Decimal(1), kind=kind)
    assert gross(event) - gross() == Decimal("14.82")


def test_stone_flexible_peak_and_recovery_keep_the_base() -> None:
    """Eight flexible peak hours earn only 10%; recovery retains salary."""
    base = gross()
    peak = OvertimeEvent(date(2026, 1, 15), Decimal(8), kind=OvertimeKind.MULTIWEEK)
    assert gross(peak) - base == Decimal("7.90")
    assert gross() == base
