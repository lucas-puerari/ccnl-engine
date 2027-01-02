"""DMO: overtime, holidays, Sundays and rest days.

Testo Unico of 29 September 2025 (PDF pages).  Art. 132 (p. 42): the hour "con la
quota oraria della retribuzione di fatto di cui all'art. 191" and the premium "sulla
quota oraria della normale retribuzione di cui all'art. 189", 15% from the 41st to
the 48th hour of the week, 20% beyond, 30% on holidays and Sundays, 50% at night.
The premiums do not cumulate (c. 5): 50% on a holiday at night, our reading.
Art. 138 (p. 44) pays a worked holiday the same way; arts. 136 and 139 (pp. 43-44)
pay "la sola maggiorazione del 30%" on a Sunday of ordinary work and on the day of
rest; art. 140 (p. 44) "la sola maggiorazione del 10%" at a motorway fuel station:
4.34 for four hours.  Art. 194 (p. 58): 168, or 195 for 45 hours, the week of the
discontinuous staff of art. 130 (p. 42) and of the fuel stations of art. 115 c. 2.

Level IV with two scatti, 1,823.00 a month, 10.8512 an hour; with a superminimo of
200 the hour is 2,023.00 / 168 = 12.0417 and the premium does not move.  Four hours:
43.4048 at the base, 48.1667 with the superminimo.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_FOUR = Decimal(4)
_TUESDAY, _SUNDAY = date(2026, 3, 10), date(2026, 3, 8)
_EASTER_MONDAY = date(2026, 4, 6)
_SUPERMINIMO = (
    IndividualElement(
        "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
    ),
)


def _paid(
    event: OvertimeEvent | HolidayWorkEvent | NightShiftEvent,
    **worker: Any,  # noqa: ANN401
) -> Decimal:
    result = commercio_run(
        event,
        month=event.event_date.month,
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        **worker,
    )
    lines = ("_evt0", "_evt0_hours")
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith(lines)), Decimal(0)
    )


@pytest.mark.parametrize(
    ("day", "kind", "before", "plain", "superminimo"),
    [
        (_TUESDAY, OvertimeKind.WEEKDAY, 40, "49.92", "54.68"),
        (_TUESDAY, OvertimeKind.WEEKDAY, 48, "52.09", "56.85"),
        (_SUNDAY, OvertimeKind.SUNDAY, 40, "56.43", "61.19"),
        (_EASTER_MONDAY, OvertimeKind.HOLIDAY, 40, "56.43", "61.19"),
        (_TUESDAY, OvertimeKind.NIGHT, 40, "65.11", "69.87"),
        (_EASTER_MONDAY, OvertimeKind.NIGHT_HOLIDAY, 40, "65.11", "69.87"),
    ],
    ids=["41-48", "past-48", "sunday", "holiday", "night", "night-holiday"],
)
def test_the_overtime_of_art_132(
    day: date, kind: OvertimeKind, before: int, plain: str, superminimo: str
) -> None:
    """Four hours: the premium is the same with a superminimo."""
    event = OvertimeEvent(day, _FOUR, kind=kind, weekly_hours_before=Decimal(before))

    assert _paid(event) == Decimal(plain)
    assert _paid(event, individual_elements=_SUPERMINIMO) == Decimal(superminimo)


def test_the_hour_of_a_week_of_45_hours() -> None:
    """Hours 46 to 49 at 1,823.00 / 195: three at 15% and one at 20%, 43.47."""
    week = WeeklyHours(Decimal(45))
    event = OvertimeEvent(_TUESDAY, _FOUR, weekly_hours_before=Decimal(45))
    paid = _paid(
        event,
        weekly_hours=week,
        full_time_weekly_hours=week,
        roles=frozenset({"custode"}),
    )

    assert paid == Decimal("43.47")


@pytest.mark.parametrize(
    ("day", "kind", "amount"),
    [
        (_EASTER_MONDAY, HolidayWorkKind.HOLIDAY, "56.42"),
        (_SUNDAY, HolidayWorkKind.SUNDAY, "13.02"),
        (_TUESDAY, HolidayWorkKind.REST_DAY, "13.02"),
    ],
    ids=["holiday", "sunday", "rest-day"],
)
def test_the_ordinary_hours_of_a_day_of_rest(
    day: date, kind: HolidayWorkKind, amount: str
) -> None:
    """The holiday pays the hour, 43.40, and 13.02; the others the 13.02."""
    assert _paid(HolidayWorkEvent(day, hours=_FOUR, kind=kind)) == Decimal(amount)


def test_the_sunday_of_a_motorway_fuel_station() -> None:
    """10% in place of 30%, by the sub-sector of the employer."""
    station = EmployerProfile(
        headcount=Headcount(20), subsector="distribuzione_carburanti_autostradale"
    )
    event = HolidayWorkEvent(_SUNDAY, hours=_FOUR, kind=HolidayWorkKind.SUNDAY)

    assert _paid(event, employer=station) == Decimal("4.34")


def test_the_night_premium_of_art_134_is_on_the_actual_pay() -> None:
    """15% of the actual hour, the superminimo in it, for four night hours.

    4 x 0.15 x 1,823.00 / 168 = 6.51; with 200 more, 4 x 0.15 x 2,023.00 / 168
    = 7.23.
    """
    event = NightShiftEvent(_TUESDAY, hours=_FOUR)

    assert _paid(event) == Decimal("6.51")
    assert _paid(event, individual_elements=_SUPERMINIMO) == Decimal("7.23")
