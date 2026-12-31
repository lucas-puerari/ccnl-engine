"""Direct checks for holiday standby multipliers."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import StandbyEvent, StandbyKind
from italian_payroll_engine.working_time.standby.handlers import _turn_pay
from italian_payroll_engine.working_time.standby.models import StandbyRules

_D = Decimal
_DAY = date(2026, 3, 15)


def _rules(multiplier: str | None) -> StandbyRules:
    """Build flat-turn rules with or without a holiday rate.

    Returns:
        A rule for a EUR 12 turn, plus a ten-percent short-turn premium.
    """
    return StandbyRules.model_validate({
        "in_tfr_base": False,
        "turn_hours": "12",
        "minimum_turn_hours": "4",
        "turn_rate": {
            "periods": [
                {"valid_from": "2026-01-01", "valid_until": None, "value": "12"}
            ]
        },
        "short_turn_premium": "0.10",
        "holiday_turn_multiplier": multiplier,
    })


@pytest.mark.parametrize(
    ("kind", "rate", "amount"),
    [(StandbyKind.HOURS, "1", "6.60"), (StandbyKind.HOLIDAY_HOURS, "2", "13.20")],
)
def test_multiplier_changes_only_holiday_turns(
    kind: StandbyKind, rate: str, amount: str
) -> None:
    """Six hours earn six hourly quotas with the short-turn premium."""
    assert _turn_pay(StandbyEvent(_DAY, kind, _D(6)), _rules("2"), "turn") == (
        _D(rate),
        _D(amount),
    )


def test_undeclared_holiday_turn_is_rejected() -> None:
    """Do not silently reprice unsupported holiday hours as ordinary standby."""
    with pytest.raises(MissingRuleError, match="requires a permitted turn"):
        _turn_pay(
            StandbyEvent(_DAY, StandbyKind.HOLIDAY_HOURS, _D(12)), _rules(None), "turn"
        )
