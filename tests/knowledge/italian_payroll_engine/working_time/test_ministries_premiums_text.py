"""Funzioni Centrali premiums on the Assistenti 2026 base of EUR 1834.56.

c84769 arts. 21 and 25 remain applicable under c246097 art. 47 p. 63.
The newer rotating shift rules are c246097 art. 28 p. 40. The ordinary
hour is 1834.56 / 156 = 11.76 (c209278 art. 29(3) p. 46).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.working_time.types import (
    HolidayWorkKind,
    OvertimeKind,
    ShiftKind,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("funzioni-centrali-aran")

_HOURS = Decimal(8)
_HOLIDAY = date(2026, 12, 8)


@pytest.mark.parametrize(
    ("day", "kind", "amount"),
    [
        pytest.param(date(2026, 12, 9), OvertimeKind.NIGHT, "66.25", id="night"),
        pytest.param(_HOLIDAY, OvertimeKind.HOLIDAY, "66.25", id="holiday"),
        pytest.param(_HOLIDAY, OvertimeKind.NIGHT_HOLIDAY, "76.44", id="both"),
    ],
)
def test_overtime_uses_one_premium_and_thirteenth_share(
    day: date, kind: OvertimeKind, amount: str
) -> None:
    """c84769 p. 31: 11.76 x 13/12 x 4 x 1.30 = 66.25 or x 1.50 = 76.44."""
    result = commercio_run(
        OvertimeEvent(day, Decimal(4), kind=kind),
        month=12,
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
    )
    assert [i.amount for i in result.pay_items if i.kind == "overtime_earning"] == [
        Decimal(amount)
    ]


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        pytest.param(
            HolidayWorkEvent(
                _HOLIDAY, hours=_HOURS, kind=HolidayWorkKind.NIGHT_HOLIDAY
            ),
            "28.22",
            id="ordinary-holiday-night",
        ),
        pytest.param(
            HolidayWorkEvent(
                date(2026, 12, 6),
                hours=_HOURS,
                kind=HolidayWorkKind.REST_DAY,
                in_periodic_shift=False,
            ),
            "47.04",
            id="missed-rest-day",
        ),
        pytest.param(
            ShiftWorkEvent(date(2026, 12, 9), hours=_HOURS, kind=ShiftKind.NIGHT),
            "28.22",
            id="rotating-night",
        ),
        pytest.param(
            ShiftWorkEvent(
                date(2026, 12, 6),
                hours=_HOURS,
                kind=ShiftKind.DAY,
                service="rotating_holiday",
            ),
            "28.22",
            id="rotating-holiday",
        ),
        pytest.param(
            HolidayWorkEvent(
                date(2026, 12, 6),
                hours=_HOURS,
                kind=HolidayWorkKind.NIGHT_HOLIDAY_SHIFT,
            ),
            "47.04",
            id="rotating-holiday-night",
        ),
        pytest.param(
            ShiftWorkEvent(
                _HOLIDAY,
                hours=_HOURS,
                kind=ShiftKind.DAY,
                service="midweek_holiday",
            ),
            "94.08",
            id="midweek-holiday",
        ),
        pytest.param(
            ShiftWorkEvent(
                _HOLIDAY,
                hours=_HOURS,
                kind=ShiftKind.NIGHT,
                service="midweek_holiday",
            ),
            "94.08",
            id="midweek-holiday-night",
        ),
        pytest.param(
            HolidayWorkEvent(
                _HOLIDAY,
                hours=_HOURS,
                kind=HolidayWorkKind.NIGHT_HOLIDAY_SHIFT,
                service="midweek_holiday",
            ),
            "94.08",
            id="midweek-holiday-night-holiday-event",
        ),
    ],
)
def test_supplements_are_paid_on_monthly_base_only(
    event: HolidayWorkEvent | ShiftWorkEvent, amount: str
) -> None:
    """c84769 p. 29 and c246097 p. 40: 8 x 11.76 x 30%, 50%, or 100%."""
    result = commercio_run(
        event, month=12, ccnl_id="funzioni-centrali-aran", level_code="ASSISTENTI"
    )
    assert [
        d.amount for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    ] == [Decimal(amount)]


@pytest.mark.parametrize(
    ("day", "kind", "service", "amount"),
    [
        pytest.param(
            date(2026, 3, 8), ShiftKind.DAY, "rotating_holiday", "28.22", id="sunday"
        ),
        pytest.param(
            date(2026, 6, 2), ShiftKind.DAY, "midweek_holiday", "94.08", id="june-day"
        ),
        pytest.param(
            date(2026, 6, 2),
            ShiftKind.NIGHT,
            "midweek_holiday",
            "94.08",
            id="june-night",
        ),
    ],
)
def test_holiday_shifts_before_the_renewal(
    day: date, kind: ShiftKind, service: str, amount: str
) -> None:
    """c209278 art. 20(5) pp. 31-32: 8 x 11.76 x 30% on a Sunday, x 100% on 2 June."""
    result = commercio_run(
        ShiftWorkEvent(day, hours=_HOURS, kind=kind, service=service),
        month=day.month,
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
    )
    assert [
        d.amount for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    ] == [Decimal(amount)]


@pytest.mark.parametrize(
    ("code", "until_january_2025", "after"),
    [
        ("ROTATING_HOLIDAY", "0.30", "0.30"),
        ("MIDWEEK_HOLIDAY_DAY", "0.40", "1.00"),
        ("MIDWEEK_HOLIDAY_NIGHT", "0.60", "1.00"),
        ("MIDWEEK_HOLIDAY_NIGHT_SHIFT", "0.60", "1.00"),
    ],
)
def test_holiday_shift_rates_by_agreement(
    code: str, until_january_2025: str, after: str
) -> None:
    """c84769 art. 19(5) p. 27: 30% + 10 and 50% + 10 points; then c209278 p. 32."""
    rules = bundled_repository().load_ccnl("funzioni-centrali-aran").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    band = next(b for b in rules.time_supplements.supplement_bands if b.code == code)
    assert band.rate.value_at(date(2025, 1, 27)) == Decimal(until_january_2025)
    assert band.rate.value_at(date(2025, 1, 28)) == Decimal(after)


def test_patron_saint_day_is_a_holiday() -> None:
    """c84769 art. 29(1), p. 35, and art. 21: 8 x 11.76 x 20% = 18.82 in Rome."""
    result = commercio_run(
        HolidayWorkEvent(date(2026, 6, 29), hours=_HOURS, kind=HolidayWorkKind.HOLIDAY),
        month=6,
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert item.amount == Decimal("18.82")
