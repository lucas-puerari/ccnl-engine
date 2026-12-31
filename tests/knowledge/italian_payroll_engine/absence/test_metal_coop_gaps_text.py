"""Metal cooperatives, signed 2025 text, PDF pp. 42, 61-62, 106 and 122-125."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    AbsentTeammateEvent,
    AbsenceEvent,
    PieceworkEvent,
    WorkInjuryEvent,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "metalmeccanica-cooperative"
_DAY = date(2026, 3, 10)
pytestmark = pytest.mark.census("metalmeccanica-cooperative")


def _run(
    *events: AbsenceEvent | PieceworkEvent | WorkInjuryEvent | AbsentTeammateEvent,
    steel: bool = False,
) -> PeriodResult:
    return regular_period(
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=3,
        events=events,
        employer=replace(EMPLOYER, subsector="siderurgia") if steel else EMPLOYER,
    )


def test_injury_waiting_and_net_target() -> None:
    """Three full days at EUR 2173.17/26 = EUR 250.75; INAIL EUR 54.43 direct."""
    result = _run(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)))
    (injury,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert injury.inputs["carenza"] == Decimal("250.75")
    # EUR 2173.17 / 173 x 40/6 x 13/12 x 60% = EUR 54.43, grossed up against 83.58.
    assert injury.inputs["indemnity"] == Decimal("54.43")
    assert injury.inputs["integration"] == Decimal("23.44")
    assert injury.inputs["indemnity_advanced"] == "no"


def test_hourly_quota_and_day_gate() -> None:
    """EUR 2173.17/173 = EUR 12.56; no separately sourced whole-day deduction."""
    assert _run(AbsenceEvent(_DAY, Decimal(1))).unpaid_absence_deduction == Decimal(
        "12.56"
    )
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        _run(AbsenceEvent(_DAY, Decimal(8), working_days=1))


def test_no_national_piecework_floor() -> None:
    """Title IV Art. 2 gives no ordinary tariff minimum: EUR 0 remains EUR 0."""
    event = PieceworkEvent(_DAY, Decimal(8), Decimal(0))
    assert _run(event).period_gross == _run().period_gross


def test_steel_interruption() -> None:
    """Eight hours on declared steel operations x EUR 2 hourly profit x 85% = 13.60."""
    event = PieceworkEvent(
        _DAY, Decimal(8), Decimal(0), "indirect_work", average_profit=Decimal(2)
    )
    assert _run(event, steel=True).period_gross - _run(
        steel=True
    ).period_gross == Decimal("13.60")


def test_travel_average() -> None:
    """Eight declared time-worked travel hours x EUR 2 prior-quarter profit = EUR 16."""
    event = PieceworkEvent(
        _DAY, Decimal(8), Decimal(0), "average", average_profit=Decimal(2)
    )
    assert _run(event).period_gross - _run().period_gross == Decimal("16.00")


def test_steel_crew_cover() -> None:
    """EUR 120 absent global pay split three ways is EUR 40 for this member."""
    event = AbsentTeammateEvent(_DAY, Decimal(120), 3)
    assert _run(event, steel=True).period_gross - _run(
        steel=True
    ).period_gross == Decimal("40.00")
