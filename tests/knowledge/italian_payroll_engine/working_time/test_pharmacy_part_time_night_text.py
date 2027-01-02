"""Private pharmacies, part-time hours, night service, on call and turns.

CCNL of 7 September 2021, arts. 15, 19, 20 and 22, PDF pp. 12-15.  The hour is 1/173 of
the month (art. 57): at level 4 1,542.75 / 173 = 8.9176 in an urban pharmacy and
1,502.06 / 173 = 8.6824 in a subsidised rural one.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    BOTH,
    RURAL,
    URBAN,
    both,
    pharmacist,
    pharmacy_run,
    total,
)

_DAY = date(2026, 3, 10)
_SUNDAY = date(2026, 3, 15)
_K = OvertimeKind


def _part_time(ccnl: str, kind: OvertimeKind, hours: int) -> Decimal:
    worker = replace(
        pharmacist(ccnl),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    event = OvertimeEvent(_DAY, Decimal(hours), kind=kind)
    return total(pharmacy_run(worker, 3, event), "_evt0")


@both("111.47", "108.53")
def test_ten_supplementary_hours(ccnl: str, amount: Decimal) -> None:
    """Art. 15 c. 4: the hour and 25%, 10 x 8.9176 x 1.25."""
    assert _part_time(ccnl, _K.SUPPLEMENTARY, 10) == amount


@both("49.94", "48.62")
def test_four_supplementary_hours_in_the_night_service(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 15 c. 5: 4 x 8.9176 x 1.40.

    Declared reading of "con le sole maggiorazioni": no other premium on top, the
    hour itself being paid.
    """
    assert _part_time(ccnl, _K.SUPPLEMENTARY_NIGHT, 4) == amount


@both("8.92", "8.68")
def test_ten_hours_moved_by_an_elastic_clause(ccnl: str, amount: Decimal) -> None:
    """Art. 15 c. 8: 10% of the hour for the first four months."""
    assert _part_time(ccnl, _K.ELASTIC_PLACEMENT, 10) == amount


@both("98.09", "95.51")
def test_ten_hours_added_by_an_elastic_clause(ccnl: str, amount: Decimal) -> None:
    """Art. 15 c. 8: the hour and 10%, 10 x 8.9176 x 1.10."""
    assert _part_time(ccnl, _K.ELASTIC_INCREASE, 10) == amount


@both("771.38", "751.04")
def test_half_the_hours_give_half_the_pay(ccnl: str, amount: Decimal) -> None:
    """Art. 14: 20 hours of 40, each element in proportion and rounded."""
    worker = replace(
        pharmacist(ccnl),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert pharmacy_run(worker, 3).period_gross == amount


@both("10.70", "10.42")
def test_twelve_hours_on_call_at_night(ccnl: str, amount: Decimal) -> None:
    """Art. 20 c. 2, under a month: 12 x 8.9176 x 10%."""
    event = StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(12))

    assert total(pharmacy_run(pharmacist(ccnl), 3, event), "_evt0") == amount


@both("154.28", "150.21")
def test_a_whole_month_on_call(ccnl: str, amount: Decimal) -> None:
    """Art. 20 c. 1 (p. 15): "10% della retribuzione di fatto mensile", 1,542.75."""
    event = StandbyEvent(_DAY, StandbyKind.MONTH, Decimal(1))

    assert total(pharmacy_run(pharmacist(ccnl), 3, event), "_evt0") == amount


@both("164.28", "160.21")
def test_a_month_on_call_counts_the_personal_pay(ccnl: str, amount: Decimal) -> None:
    """Art. 55 (p. 24): with a superminimo of 100.00, 10% of 1,642.75."""
    personal = (IndividualElement(code="superminimo", monthly=Decimal(100)),)
    worker = replace(pharmacist(ccnl), individual_elements=personal)
    event = StandbyEvent(_DAY, StandbyKind.MONTH, Decimal(1))

    assert total(pharmacy_run(worker, 3, event), "_evt0") == amount


@both("8.56", "8.34")
def test_eight_hours_on_call_on_a_sunday(ccnl: str, amount: Decimal) -> None:
    """Art. 20 c. 2: "viene elevata al 12%", 8 x 8.9176 x 12%."""
    event = StandbyEvent(_SUNDAY, StandbyKind.HOLIDAY_HOURS, Decimal(8))

    assert total(pharmacy_run(pharmacist(ccnl), 3, event), "_evt0") == amount


@both("9.27", "9.03")
@pytest.mark.parametrize("kind", [HolidayWorkKind.SUNDAY, HolidayWorkKind.REST_DAY])
def test_a_turn_on_a_sunday_has_eight_hours_at_most(
    ccnl: str, amount: Decimal, kind: HolidayWorkKind
) -> None:
    """Art. 22: 13% of the hour "entro il limite di otto", 8 x 8.9176 x 13%."""
    worker = pharmacist(ccnl)
    turn = HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=kind)

    assert total(pharmacy_run(worker, 3, turn), "_evt0") == amount
    with pytest.raises(InvalidInputError):
        pharmacy_run(worker, 3, replace(turn, hours=Decimal(10)))


def _nights(ccnl: str, *nights: tuple[str, int]) -> Decimal:
    events = tuple(
        NightShiftEvent(_DAY, hours=Decimal(h), service=service)
        for service, h in nights
    )
    result = pharmacy_run(pharmacist(ccnl), 3, *events)
    return sum((i.amount for i in result.pay_items if "_evt" in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("nights", "urban", "rural"),
    [
        ((("doors_open", 8),), "14.27", "13.89"),
        ((("doors_open_beyond_8", 2),), "21.41", "20.83"),
        ((("doors_closed", 8),), "11.41", "11.11"),
        ((("doors_closed_beyond_8", 2),), "19.62", "19.10"),
        ((("doors_open", 3), ("doors_closed", 5)), "12.48", "12.16"),
    ],
    ids=["open", "open-beyond", "closed", "closed-beyond", "mixed"],
)
@pytest.mark.parametrize(
    "ccnl", [pytest.param(URBAN, marks=BOTH[0]), pytest.param(RURAL, marks=BOTH[1])]
)
def test_the_night_service_by_the_doors(
    ccnl: str, nights: tuple[tuple[str, int], ...], urban: str, rural: str
) -> None:
    """Art. 19: 20% with the doors open and 16% closed for eight hours.

    Past them the hour too, with 20% or 10%: 2 x 8.9176 + 3.57 = 21.41 and
    17.84 + 1.78 = 19.62.  Mixed, "come al punto a)" and "come al punto b)": 5.35 and
    7.13.
    """
    assert _nights(ccnl, *nights) == Decimal(urban if ccnl == URBAN else rural)


@both("69.56", "67.72")
def test_six_hours_of_night_service_on_a_holiday(ccnl: str, amount: Decimal) -> None:
    """Art. 19 (p. 15), 25 April: the hour and 30%, 6 x 8.9176 x 1.30."""
    event = HolidayWorkEvent(
        date(2026, 4, 25), hours=Decimal(6), kind=HolidayWorkKind.NIGHT_HOLIDAY
    )
    result = pharmacy_run(pharmacist(ccnl), 4, event)

    assert total(result, "_evt0", "_evt0_hours") == amount


@both("10.70", "10.42")
def test_the_hour_past_the_fortieth_is_overtime(ccnl: str, amount: Decimal) -> None:
    """Arts. 16 and 18: 40 hours a week, then 8.9176 x 1.20."""
    hour = OvertimeEvent(_DAY, Decimal(1), kind=_K.WEEKDAY)
    worked = pharmacy_run(pharmacist(ccnl), 3, hour)
    plain = pharmacy_run(pharmacist(ccnl), 3)

    assert worked.period_gross - plain.period_gross == amount
