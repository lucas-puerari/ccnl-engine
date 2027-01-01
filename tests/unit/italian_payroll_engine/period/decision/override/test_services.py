"""Caller-supplied amounts have a distinct decision from a computed price."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, DecisionOrigin
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import (
    AbsenceEvent,
    BilateralFundEvent,
    BoardTakenEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
    TerminationTFREvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.period.decision.override.services import (
    caller_supplied_decisions,
)
from italian_payroll_engine.working_time.hourly.services import hourly_terms
from tests.unit.italian_payroll_engine.working_time.category.builders import (
    SUNDAY,
    TERME,
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("event", "capability", "reason", "fields", "amount"),
    [
        (
            BilateralFundEvent(_DAY, Decimal(7), Decimal(9)),
            "bilateral_funds",
            "caller_supplied_amount",
            "employee_amount,employer_amount",
            Decimal(7 + 9),
        ),
        (
            TravelAllowanceEvent(
                _DAY,
                days=3,
                outside_municipality=True,
                meals_lodging="none",
                daily_amount=Decimal("17.45"),
            ),
            "travel_allowance",
            "caller_supplied_amount",
            "daily_amount",
            3 * Decimal("17.45"),
        ),
        (
            BoardTakenEvent(
                _DAY,
                meals=2,
                breakfasts=1,
                overnights=1,
                meal_price=Decimal("1.35"),
                breakfast_price=Decimal("0.80"),
            ),
            "board_price",
            "caller_supplied_amount",
            "meal_price,breakfast_price",
            2 * Decimal("1.35") + Decimal("0.80"),
        ),
        (
            BoardTakenEvent(
                _DAY,
                live_in="lodging",
                live_in_charged=True,
                live_in_value=Decimal("42.345"),
            ),
            "board_price",
            "caller_supplied_amount",
            "live_in_value",
            Decimal("42.35"),  # Monthly value rounded half up to cents.
        ),
        (
            AbsenceEvent(_DAY, Decimal(3), hourly_rate=Decimal("12.50")),
            "absence",
            "caller_supplied_rate",
            "hourly_rate",
            -3 * Decimal("12.50"),
        ),
        (
            TerminationTFREvent(_DAY, separate_tax_rate=Decimal("0.23")),
            "termination_tfr",
            "caller_override",
            "separate_tax_rate",
            None,
        ),
    ],
)
def test_caller_decision_prices_only_what_the_caller_stated(
    event: WorkEvent, capability: str, reason: str, fields: str, amount: Decimal | None
) -> None:
    """Sum stated shares and units, preserve an absence's sign and omit unknown TFR."""
    ccnl = load_ccnl("commercio-confcommercio")
    (decision,) = caller_supplied_decisions((event,), ccnl, "4")
    assert decision.capability == capability
    assert decision.reason_code == reason
    assert decision.inputs["fields"] == fields
    for name in fields.split(","):
        assert decision.inputs[name] == getattr(event, name)
    assert decision.amount == amount
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule_version == "request"
    assert decision.origin is DecisionOrigin.CALLER_SUPPLIED
    assert decision.source is None
    assert decision.rule == f"request:events[0].{type(event).__name__}"


def test_a_travel_allowance_without_a_stated_daily_amount_has_no_override() -> None:
    """The CCNL sets the diaria when the caller provides only the trip facts."""
    event = TravelAllowanceEvent(
        _DAY,
        days=2,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(8),
    )

    ccnl = load_ccnl("commercio-confcommercio")

    assert caller_supplied_decisions((event,), ccnl) == ()


@pytest.mark.parametrize(
    ("level", "amount"), [("4", Decimal("26.00")), ("Q", Decimal("0.00"))]
)
def test_caller_hourly_rate_uses_the_workers_overtime_band(
    level: str, amount: Decimal
) -> None:
    """Gas Acqua art. 27: 2 * EUR 10 * 1.30 at level 4, nothing above level 6."""
    event = OvertimeEvent(_DAY, Decimal(2), hourly_rate=Decimal(10))

    (decision,) = caller_supplied_decisions(
        (event,), load_ccnl("gas-acqua-utilitalia"), level
    )

    assert decision.amount == amount


def test_caller_hourly_rate_uses_night_overtime_tiers_on_the_weekly_rest_day() -> None:
    """Terme art. 24: the ninth hour earns a 100% premium on its CCNL base."""
    ordinary = HolidayWorkEvent(SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.REST_DAY)
    overtime = OvertimeEvent(
        SUNDAY,
        Decimal(1),
        hourly_rate=Decimal(12),
        kind=OvertimeKind.NIGHT_HOLIDAY,
    )
    ctx = context(TERME, "4", ordinary, overtime, category=WorkerCategory.OPERAIO)

    (decision,) = caller_supplied_decisions(
        ctx.request.events,
        ctx.contract.ccnl,
        ctx.request.level_code,
        hourly_terms(ctx),
        ctx.request.weekly_rest_day,
    )

    # EUR 12 for the hour plus (1056.20 minimo + 514.86 contingenza) / 173.33.
    assert decision.amount == Decimal("21.06")
