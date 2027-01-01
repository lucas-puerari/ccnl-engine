"""A stay past the continuous limit is paid nothing of the allowance.

Funzioni locali art. 57 c. 8: no trasferta after the first 240 days.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.travel.mission.handlers import (
    _handle_mission,
)
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def _context() -> _EventHandlerCtx:
    """Build the Funzioni locali context.

    Returns:
        Context with the 240-day limit.
    """
    work = present(load_ccnl("funzioni-locali-aran").work_rules)
    rules = load_variable_pay_rules(2026)
    opening = event_context(
        CompetencePeriod(year=2026, month=3),
        date(2026, 3, 27),
        load_policy_resolver(),
        PolicyContext(year=2026, as_of=date(2026, 3, 1)),
        fringe_threshold_of(rules.fringe_benefit, 2026, with_children=False),
    )
    return replace(
        opening,
        evt_id="trip",
        travel_allowance=rules.travel_allowance,
        ccnl_travel=TravelTerms(work.travel_allowance, "funzioni-locali-aran"),
    )


def test_a_day_past_the_limit_leaves_only_the_decision_of_the_cut() -> None:
    """The 241st day of the same stay."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        True,
        "none",
        daily_amount=Decimal(50),
        tfr_base="none",
        mission_day=241,
    )
    effect = _handle_mission(event, _context())

    assert effect.items == []
    assert [d.reason_code for d in effect.decisions] == ["continuous_mission_limit"]


def test_unlimited_mission_prices_the_declared_days() -> None:
    """Without CCNL terms, three days at 50 exceed the daily cap by 3.52 each."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10), 3, True, "none", daily_amount=Decimal(50), tfr_base="none"
    )
    effect = _handle_mission(event, replace(_context(), ccnl_travel=None))

    decision = next(d for d in effect.decisions if d.capability == "travel_allowance")
    assert decision.inputs["days"] == "3"
    assert decision.amount == Decimal("10.56")


def test_mission_within_limit_prices_all_days() -> None:
    """Days 238 through 240 are all eligible under the 240-day limit."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        3,
        True,
        "none",
        daily_amount=Decimal(50),
        tfr_base="none",
        mission_day=238,
    )
    effect = _handle_mission(event, _context())

    decision = next(d for d in effect.decisions if d.reason_code == "above_cap")
    assert decision.inputs["days"] == "3"
    assert decision.amount == Decimal("10.56")  # 3 * (50 - 46.48)
    assert all(d.reason_code != "continuous_mission_limit" for d in effect.decisions)


def test_partially_cut_mission_prices_only_eligible_days() -> None:
    """Days 239 and 240 are payable; day 241 is not."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        3,
        True,
        "none",
        daily_amount=Decimal(50),
        tfr_base="none",
        mission_day=239,
    )
    effect = _handle_mission(event, _context())

    decision = next(d for d in effect.decisions if d.reason_code == "above_cap")
    assert decision.inputs["days"] == "2"
    assert decision.amount == Decimal("7.04")  # 2 * (50 - 46.48)
    cutoff = next(
        d for d in effect.decisions if d.reason_code == "continuous_mission_limit"
    )
    assert cutoff.inputs == {"limit": "240", "declared_days": "3", "paid_days": "2"}
