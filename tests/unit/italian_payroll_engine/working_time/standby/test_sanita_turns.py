"""Art. 60-61 event allowances: 2 * 12h on-call + 6h on-call + 3 * 8h night.

= 43.38 + 11.93 + 65.76 = EUR 121.07 for one hand-computed month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import SeriesGapError
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import (
    NightShiftEvent,
    ShiftKind,
    ShiftWorkEvent,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.working_time.standby.handlers import _turn_pay
from italian_payroll_engine.working_time.standby.models import StandbyRules


@pytest.mark.parametrize(
    "event",
    [
        StandbyEvent(date(2020, 10, 8), StandbyKind.HOURS, Decimal(12)),
        ShiftWorkEvent(date(2020, 10, 8), hours=Decimal(8), kind=ShiftKind.NIGHT),
        NightShiftEvent(date(2020, 10, 8), hours=Decimal(8)),
    ],
)
def test_signing_day_does_not_receive_new_rates(
    event: ShiftWorkEvent | NightShiftEvent | StandbyEvent,
) -> None:
    """On 8 October, 12h standby and 8h night earn EUR 0 at new rates.

    From 9 October they would earn EUR 21.69 and 8 * 2.74 = EUR 21.92.
    """
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    if isinstance(event, StandbyEvent):
        assert work.standby_rules is not None
        with pytest.raises(MissingRuleError, match="starts on 2020-10-09"):
            _turn_pay(event, work.standby_rules, "ccnl/sanita-privata-aiop-aris")
    else:
        assert work.time_supplements is not None
        code = (
            "NIGHT_SHIFT_FIXED" if isinstance(event, ShiftWorkEvent) else "NIGHT_FIXED"
        )
        band = next(b for b in work.time_supplements.supplement_bands if b.code == code)
        with pytest.raises(SeriesGapError):
            band.rate.value_at(event.event_date)


def test_rates_begin_day_after_signing() -> None:
    """On 9 October, 12h standby plus 8 night hours pay 21.69 + 21.92 = EUR 43.61."""
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    assert work.standby_rules is not None
    assert work.time_supplements is not None
    event = StandbyEvent(date(2020, 10, 9), StandbyKind.HOURS, Decimal(12))
    _, standby_pay = _turn_pay(
        event, work.standby_rules, "ccnl/sanita-privata-aiop-aris"
    )
    night = next(
        b
        for b in work.time_supplements.supplement_bands
        if b.code == "NIGHT_SHIFT_FIXED"
    )
    night_pay = night.rate.value_at(date(2020, 10, 9)) * Decimal(8)
    assert (standby_pay, night_pay) == (Decimal("21.69"), Decimal("21.92"))


@pytest.mark.parametrize(
    ("hours", "expected"), [(4, "3.98"), (6, "5.96"), (11, "10.94"), (12, "10.85")]
)
def test_art_22_share_precedes_rounding_on_both_turn_bands(
    hours: int, expected: str
) -> None:
    """Apply ½ to the unrounded Art. 60 amount, including the short-turn 10%."""
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    assert work.standby_rules is not None
    event = StandbyEvent(date(2026, 3, 10), StandbyKind.HOURS, Decimal(hours))
    rate, pay = _turn_pay(
        event, work.standby_rules, "sanita", hours_share=Decimal("0.5")
    )
    assert rate == Decimal("1.8075")
    assert pay == Decimal(expected)


@pytest.mark.parametrize("missing", ["bands", "call_fee"])
def test_non_turn_rules_require_all_legacy_rate_inputs(missing: str) -> None:
    """A legacy band must have its bands and call fee (e.g. EUR 21.69).

    The hourly divisor may be missing: the CCNL then pays by the day only.
    """
    data = {
        "in_tfr_base": False,
        "bands": [{"levels": ["D"], "rates": _legacy_rates()}],
        "hourly_divisor": "16",
        "call_fee": _legacy_rates()["worked_day"],
    }
    data.pop(missing)
    with pytest.raises(
        ValueError, match="without turn_rate require bands and call_fee"
    ):
        StandbyRules.model_validate(data)


def _legacy_rates() -> dict[str, object]:
    series = {
        "periods": [{"valid_from": "2020-10-09", "valid_until": None, "value": "21.69"}]
    }
    return dict.fromkeys(
        (
            "worked_day",
            "rest_day",
            "holiday",
            "week",
            "week_holiday",
            "week_holiday_rest_day",
        ),
        series,
    )
