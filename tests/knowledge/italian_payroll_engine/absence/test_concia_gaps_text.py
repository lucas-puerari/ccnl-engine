"""Concia, signed 2021 text, arts. 19, 49 and 60 (PDF pp. 31, 67-69, 76-77)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import PieceworkEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import Permanent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "concia-unic"
_DAY = date(2026, 3, 9)
pytestmark = pytest.mark.census("concia-unic")


def test_injury_waiting_and_net_target() -> None:
    """Three statutory waiting days rise from 60% to full pay, then INAIL offsets."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="D1",
        month=3,
        events=(WorkInjuryEvent(_DAY, date(2026, 3, 13)),),
    )
    (injury,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    # (2041.99 + 123.67 + 10.33) / 26 times three full waiting days.
    assert injury.inputs["carenza"] == Decimal("251.07")
    # INAIL: EUR 2175.99 / 173 x 40/6 x 13/12 x 60% = EUR 54.50.
    # The employer pays the residual of EUR 83.69 after grossing up INAIL.
    assert injury.inputs["indemnity"] == Decimal("54.50")
    assert injury.inputs["indemnity_advanced"] == "no"
    assert injury.inputs["integration"] == Decimal("23.49")


def test_piecework_floor() -> None:
    """Eight eligible hours at 2041.99 / 173 x 4% add EUR 3.78 to zero profit."""
    event = PieceworkEvent(_DAY, Decimal(8), Decimal(0))
    result = regular_period(
        ccnl_id=_AGREEMENT, level_code="D1", month=3, events=(event,)
    )
    assert paid(result, "_piecework_minimum") == Decimal("3.78")


def test_piecework_settling() -> None:
    """Eight hours x EUR 2 prior hourly profit x 85% = EUR 13.60."""
    event = PieceworkEvent(
        _DAY, Decimal(8), Decimal(0), "settling", average_profit=Decimal(2)
    )
    result = regular_period(
        ccnl_id=_AGREEMENT, level_code="D1", month=3, events=(event,)
    )
    assert paid(result, "_piecework_minimum") == Decimal("13.60")


@pytest.mark.parametrize("agreed", [None, Decimal("21.23")], ids=["table", "override"])
def test_delegated_dues(agreed: Decimal | None) -> None:
    """December 2025: (2001.99 + 120.59) x 1% = EUR 21.23, excluding EDR."""
    employment = Employment(
        ccnl_id=_AGREEMENT, level_code="D1", contract_type=Permanent()
    )
    delegated = replace(
        employment, union_dues_from=date(2026, 1, 1), union_dues_amount=agreed
    )
    plain = regular_period(employment=employment, month=3)
    dues = regular_period(employment=delegated, month=3)
    assert dues.period_gross == plain.period_gross
    assert dues.period_net == plain.period_net - Decimal("21.23")
