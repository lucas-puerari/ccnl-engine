"""The hourly divisor of a level takes the place of the CCNL's."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.hourly.models import HourlyPay
from ccnl_engine.working_time.week.rules import with_level_divisor

_ANCE = load_ccnl("edilizia-ance")
_DAY = date(2026, 4, 1)


def test_a_level_with_a_divisor_swaps_it_in() -> None:
    """D1 sets 208: the CCNL of the run divides by 208."""
    ccnl = with_level_divisor(_ANCE, "D1")

    assert ccnl.parameters.hourly_divisor.value_at(_DAY) == Decimal(208)


@pytest.mark.parametrize("code", ["1", "unknown", None])
def test_other_levels_keep_the_ccnl_divisor(code: str | None) -> None:
    """No divisor of the level, or no such level: the CCNL unchanged."""
    assert with_level_divisor(_ANCE, code) is _ANCE


def test_the_holiday_hours_of_a_level() -> None:
    """9.6 hours for D1 and D2, 8 for the others and without a level."""
    spec = _ANCE.parameters.hourly_pay
    assert spec is not None

    assert spec.holiday_hours_of("D2") == Decimal("9.6")
    assert spec.holiday_hours_of("1") == Decimal(8)
    assert spec.holiday_hours_of(None) == Decimal(8)


@pytest.mark.parametrize(
    ("hours", "by_level"),
    [(None, {"D1": Decimal("9.6")}), (Decimal(8), {"D1": Decimal(0)})],
)
def test_hours_by_level_need_hours_and_must_be_positive(
    hours: Decimal | None, by_level: dict[str, Decimal]
) -> None:
    """Hours by level without the hours of the others, or of zero, fail."""
    spec = _ANCE.parameters.hourly_pay
    assert spec is not None
    data = spec.model_dump() | {
        "holiday_hours": hours,
        "holiday_hours_by_level": by_level,
    }
    if hours is None:
        data["holiday_provenance"] = None

    with pytest.raises(ValueError, match="holiday hours"):
        HourlyPay.model_validate(data)
