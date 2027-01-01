"""Hour tiers of the day, alone and together with those of the week and year.

Federmeccanica art. 7 (CCNL 2021, PDF p. 161): 25% for the "prime due ore"
of a day, 30% for the "ore successive"; radiotelevisive art. 44: occasional
overtime 33% for the first hour of the day, 34% after it, as past 48 hours a
week.  EUR 10 an hour throughout.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import DecisionOrigin
from italian_payroll_engine.event.facade import BonusEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.policies import (
    TIER_NOT_APPLIED,
)
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)

_DAY = date(2026, 3, 10)
_METAL = "metalmeccanico-federmeccanica"


def _event(
    hours: str,
    kind: OvertimeKind = OvertimeKind.WEEKDAY,
    *,
    day: date = _DAY,
    week: str | None = None,
    year: str | None = None,
) -> OvertimeEvent:
    return OvertimeEvent(
        day,
        Decimal(hours),
        Decimal(10),
        kind=kind,
        weekly_hours_before=None if week is None else Decimal(week),
        yearly_overtime_hours_before=None if year is None else Decimal(year),
    )


def _paid(slug: str, level: str, *events: object) -> list[Decimal]:
    result = _run(*events, ccnl=(slug, level))
    assert TIER_NOT_APPLIED not in {i.code for i in result.issues}
    return [i.amount for i in result.pay_items if i.kind == "overtime_earning"]


@pytest.mark.parametrize(
    ("events", "pay"),
    [
        # One hour at 12.50, then one at 12.50 and one at 13.00.
        ((_event("1"), _event("2")), ["12.50", "25.50"]),
        # The day is over the two hours: 2 x 13.00.
        ((_event("3"), _event("2")), ["38.00", "26.00"]),
        # Another day starts again at 25%.
        ((_event("2"), _event("2", day=date(2026, 3, 11))), ["25.00", "25.00"]),
        # The caller's multiplier pays its event and its hours count.
        (
            (replace(_event("2"), multiplier=Decimal("1.25")), _event("1")),
            ["25.00", "13.00"],
        ),
        # Two daytime hours, then a night hour of a turnista at 45%.
        (
            (
                _event("2"),
                replace(_event("1", OvertimeKind.NIGHT), in_periodic_shift=True),
            ),
            ["25.00", "14.50"],
        ),
        # Two night hours, then a daytime hour at 30%.
        (
            (_event("2", OvertimeKind.NIGHT), _event("1")),
            ["30.00", "13.00"],
        ),
        # Other events of the day hold no overtime hour.
        (
            (BonusEvent(_DAY, Decimal(100), kind="contract_renewal"), _event("2")),
            ["25.00"],
        ),
    ],
    ids=[
        "crossing",
        "past",
        "two-days",
        "caller",
        "day-then-night",
        "night-then-day",
        "bonus",
    ],
)
def test_the_overtime_of_a_day_is_one_count(
    events: tuple[object, ...], pay: list[str]
) -> None:
    """Federmeccanica C3: each event starts where the day stands."""
    assert _paid(_METAL, "C3", *events) == [Decimal(p) for p in pay]


def test_banked_hours_count_in_the_day() -> None:
    """Metalmeccanica cooperative: 2 x 10 x 25% x 50% = 2.50, then 13.00."""
    events = (replace(_event("2"), banked=True), _event("1"))
    assert _paid("metalmeccanica-cooperative", "C3", *events) == [
        Decimal("2.50"),
        Decimal("13.00"),
    ]


def test_the_caller_decision_reports_the_amount_paid() -> None:
    """The second event, with the caller's rate, reads the same position."""
    result = _run(_event("2"), _event("1"), ccnl=(_METAL, "C3"))
    amounts = [
        d.amount
        for d in result.decisions
        if d.capability == "overtime" and d.origin is DecisionOrigin.CALLER_SUPPLIED
    ]
    assert amounts == [Decimal("25.00"), Decimal("13.00")]


def test_the_rule_of_the_tier_paid_is_cited() -> None:
    """An event past the two hours cites the band of the "ore successive"."""
    result = _run(_event("2"), _event("1"), ccnl=(_METAL, "C3"))
    rules = [
        d.rule
        for d in result.decisions
        if d.reason_code == "ccnl_overtime_band_applied"
    ]
    assert [r.partition("[")[2] for r in rules] == ["OT_DIURNO]", "OT_DIURNO_EXTRA]"]
