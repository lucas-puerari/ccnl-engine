"""The continuous-stay limit and the meal cap name the input to correct."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.receipts.rules import (
    meal_daily,
    mission_cutoff,
    paid_mission_days,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.travel.receipts.models import (
        MissionExpenses,
        MissionLimit,
    )


def _clause() -> MissionExpenses:
    work = load_ccnl("funzioni-locali-aran").work_rules
    assert work is not None
    assert work.travel_allowance is not None
    assert work.travel_allowance.mission_expenses is not None
    return work.travel_allowance.mission_expenses


def _limit() -> MissionLimit:
    limit = _clause().continuous_limit
    assert limit is not None
    return limit


def _event(days: int = 3, **facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=days,
        outside_municipality=True,
        meals_lodging="none",
        **facts,  # type: ignore[arg-type]
    )


def test_a_long_mission_needs_the_day_of_the_stay() -> None:
    """Past two months the run cannot tell which days are within the limit."""
    event = _event(mission_over_two_months=True)

    with pytest.raises(InvalidInputError, match="mission_day") as raised:
        paid_mission_days(event, _limit())

    assert raised.value.field == "TravelAllowanceEvent.mission_day"
    assert raised.value.feature == "travel_allowance"


def test_a_mileage_refund_across_the_limit_must_be_split() -> None:
    """The block starts on the last payable day: one of its three days is paid."""
    limit = _limit()
    event = _event(mission_day=limit.days, mileage_reimbursement=Decimal(50))

    with pytest.raises(InvalidInputError, match="continuous mission limit") as raised:
        paid_mission_days(event, limit)

    assert raised.value.field == "TravelAllowanceEvent.mileage_reimbursement"
    assert raised.value.feature == "travel_allowance"


def test_the_cut_of_the_days_cites_the_clause_of_the_limit() -> None:
    """The decision points to the source of the limit it applied."""
    limit = _limit()

    decision = mission_cutoff(_event(), limit, 1, "2026")

    assert limit.provenance.location is not None
    assert decision.source == limit.provenance.location


def test_a_meal_receipt_needs_the_hours_of_the_mission() -> None:
    """The cap depends on the duration of the mission."""
    with pytest.raises(InvalidInputError, match="documented meal cap") as raised:
        meal_daily(_event(eligible_meal_expenses=Decimal(20)), _clause())

    assert raised.value.field == "TravelAllowanceEvent.mission_hours"
    assert raised.value.feature == "travel_allowance"
