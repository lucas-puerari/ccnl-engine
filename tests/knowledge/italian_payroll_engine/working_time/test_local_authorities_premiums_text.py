"""Local Authority overtime and ordinary premiums.

2019-2021 Art. 32, PDF p. 43; 2022-2024 Arts. 25-26, PDF pp. 35-37.
March 2026 Istruttore: 2,019.63/156 = 12.94635 per ordinary hour;
2,019.63 x 13/12/156 = 14.02535 per overtime hour. No compartment
allowance enters either base in this worker's example.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    OvertimeEvent,
    ShiftWorkEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from italian_payroll_engine.working_time.types import (
    HolidayWorkKind,
    OvertimeKind,
    ShiftKind,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("funzioni-locali-aran")

_MARCH = date(2026, 3, 10)
_EASTER_MONDAY = date(2026, 4, 6)


def _pay(
    event: HolidayWorkEvent | ShiftWorkEvent | OvertimeEvent, *, part_time: bool = False
) -> Decimal:
    """Return the cash posted for one declared work event.

    Returns:
        The added gross pay on the first event.
    """
    result = commercio_run(
        event,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        month=event.event_date.month,
        weekly_hours=WeeklyHours(Decimal(18)) if part_time else None,
        full_time_weekly_hours=WeeklyHours(Decimal(36)) if part_time else None,
    )
    return sum((i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0))


def _personal(
    event: HolidayWorkEvent | ShiftWorkEvent | OvertimeEvent,
    code: str,
    monthly: str,
    level: str = "ISTRUTTORI",
) -> Decimal:
    """Pay one event of a worker with one individual element.

    Returns:
        The added gross pay of the event.
    """
    result = commercio_run(
        event,
        ccnl_id="funzioni-locali-aran",
        level_code=level,
        month=event.event_date.month,
        individual_elements=(IndividualElement(code, Decimal(monthly)),),
    )
    return sum((i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("kind", "day", "amount"),
    [
        (OvertimeKind.WEEKDAY, _MARCH, "64.52"),
        (OvertimeKind.NIGHT, _MARCH, "72.93"),
        (OvertimeKind.HOLIDAY, _EASTER_MONDAY, "72.93"),
        (OvertimeKind.NIGHT_HOLIDAY, _EASTER_MONDAY, "84.15"),
        (OvertimeKind.SATURDAY, date(2026, 3, 14), "64.52"),
    ],
    ids=["daytime", "night", "midweek-holiday", "night-holiday", "nonworking-weekday"],
)
def test_overtime_uses_the_hour_with_its_thirteenth_share(
    kind: OvertimeKind, day: date, amount: str
) -> None:
    """Four hours at 14.02535 times 1.15, 1.30 or 1.50."""
    assert _pay(OvertimeEvent(day, hours=Decimal(4), kind=kind)) == Decimal(amount)


def test_ordinary_week_supplies_the_injury_reference() -> None:
    """Art. 29(1), p. 39: 36/6 reference hours give the EUR 51.29 offset."""
    work = load_ccnl("funzioni-locali-aran").work_rules
    assert work is not None
    assert work.time_supplements is not None
    normal = work.time_supplements.normal_week
    assert normal is not None
    assert normal.hours_at("ISTRUTTORI", _MARCH) == Decimal(36)
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 6)),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        employer=EmployerProfile(Headcount(20), inail_rate=Decimal(4)),
    )
    (injury,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert injury.inputs["indemnity"] == Decimal("51.29")


def test_part_time_beyond_the_full_week_gets_overtime() -> None:
    """Art. 55(7), p. 77: four declared hours beyond 36 still pay 64.52."""
    assert _pay(OvertimeEvent(_MARCH, hours=Decimal(4)), part_time=True) == Decimal(
        "64.52"
    )


@pytest.mark.parametrize(
    ("monthly", "annual", "before", "amount"),
    [(80, None, 4, "65.46"), (80, None, 18, "68.31"), (None, 800, 198, "68.31")],
    ids=["standard", "monthly-crossing", "annual-crossing"],
)
def test_supplementary_hours_use_the_global_hour_and_the_correct_threshold(
    monthly: int | None, annual: int | None, before: int, amount: str
) -> None:
    """Art. 55(2,5-6), pp. 76-77: (2,019.63 x 13/12 + 32.06) / 156."""
    event = OvertimeEvent(
        _MARCH,
        hours=Decimal(4),
        kind=OvertimeKind.SUPPLEMENTARY,
        supplementary_hours_before=Decimal(before),
        agreed_monthly_hours=None if monthly is None else Decimal(monthly),
        agreed_annual_hours=None if annual is None else Decimal(annual),
    )
    assert _pay(event, part_time=True) == Decimal(amount)


def test_rotating_day_shift() -> None:
    """Art. 25(1-2,5), pp. 35-36: eight rostered hours at 10% earn 10.36."""
    assert _pay(
        ShiftWorkEvent(_MARCH, hours=Decimal(8), kind=ShiftKind.DAY)
    ) == Decimal("10.36")


@pytest.mark.parametrize(
    ("day", "amount"),
    [
        (date(2026, 3, 7), "10.36"),
        (date(2026, 3, 8), "31.07"),
        (_EASTER_MONDAY, "103.57"),
        (date(2026, 4, 25), "103.57"),
        (date(2026, 11, 1), "31.07"),
    ],
    ids=["saturday", "sunday", "midweek-holiday", "holiday-saturday", "holiday-sunday"],
)
def test_the_day_shift_of_a_sunday_or_a_holiday(day: date, amount: str) -> None:
    """Art. 25(5), p. 36: "festivo" 30%, "festivo infrasettimanale" 100%.

    C. 5-bis: work "in giorno festivo infrasettimanale da parte del personale
    turnista" has letter (d). Eight hours at 12.94635 are 103.57, 30% of them
    31.07, 10% of them 10.36.
    """
    event = ShiftWorkEvent(day, hours=Decimal(8), kind=ShiftKind.DAY)
    assert _pay(event) == Decimal(amount)


def test_the_patron_saint_day_is_a_midweek_holiday() -> None:
    """Tuesday 10 March as the local patron saint day: letter (d), 103.57."""
    result = commercio_run(
        ShiftWorkEvent(_MARCH, hours=Decimal(8), kind=ShiftKind.DAY),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        employer=EmployerProfile(Headcount(20), patron_saint_day="03-10"),
    )
    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal("103.57")
    ]


@pytest.mark.parametrize(
    ("day", "amount"),
    [
        (date(2026, 3, 6), "31.07"),
        (date(2026, 3, 7), "51.79"),
        (date(2026, 3, 8), "51.79"),
        (date(2026, 4, 30), "51.79"),
        (date(2026, 5, 1), "51.79"),
        (date(2026, 3, 9), "51.79"),
    ],
    ids=["friday", "saturday", "sunday", "holiday-eve", "holiday", "patron-saint-eve"],
)
def test_the_night_shift_of_a_sunday_or_a_holiday(day: date, amount: str) -> None:
    """Art. 25(3)(e) and (5)(c), p. 36: the "festivo-notturno" earns 50%.

    It runs "tra le ore 22 del giorno prefestivo e le ore 6 del giorno
    festivo" and from 22:00 of the holiday to 6:00 of the day after. Eight
    hours at 12.94635 are 103.57: 51.79 festive, 31.07 on another night. The
    local patron saint day is here Tuesday 10 March.
    """
    result = commercio_run(
        ShiftWorkEvent(day, hours=Decimal(8), kind=ShiftKind.NIGHT),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        month=day.month,
        employer=EmployerProfile(Headcount(20), patron_saint_day="03-10"),
    )
    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal(amount)
    ]


def test_rotating_night_shift() -> None:
    """Eight rostered night hours: 30% x 8 x 12.94635 = 31.07."""
    assert _pay(
        ShiftWorkEvent(_MARCH, hours=Decimal(8), kind=ShiftKind.NIGHT)
    ) == Decimal("31.07")


@pytest.mark.parametrize(
    ("kind", "day", "service", "amount"),
    [
        (HolidayWorkKind.HOLIDAY, _EASTER_MONDAY, None, "20.71"),
        (HolidayWorkKind.NIGHT_HOLIDAY, _EASTER_MONDAY, None, "31.07"),
        (HolidayWorkKind.NIGHT_HOLIDAY_SHIFT, date(2026, 4, 5), None, "51.79"),
        (HolidayWorkKind.REST_DAY, date(2026, 3, 15), None, "51.79"),
        (HolidayWorkKind.HOLIDAY, _EASTER_MONDAY, "midweek_holiday_shift", "103.57"),
        (HolidayWorkKind.HOLIDAY, date(2026, 1, 6), "midweek_holiday_shift", "103.57"),
    ],
    ids=[
        "ordinary",
        "ordinary-night",
        "rotating-night",
        "rest-day",
        "midweek-shift",
        "midweek-shift-predecessor",
    ],
)
def test_holiday_and_rest_day_premiums(
    kind: HolidayWorkKind, day: date, service: str | None, amount: str
) -> None:
    """Pay only the applicable percentage on 8 ordinary hours; no rateo."""
    assert _pay(
        HolidayWorkEvent(day, hours=Decimal(8), kind=kind, service=service)
    ) == Decimal(amount)


@pytest.mark.parametrize(
    ("hours", "amount"),
    [("1.25", "20.16"), ("1", "16.13"), ("3", "48.39"), ("2", "32.26")],
    ids=["clothing", "between-offices", "driver", "driver-below-weekly-limit"],
)
def test_authorised_overtime_includes_qualifying_travel(
    hours: str, amount: str
) -> None:
    """Authorised time at 14.02535 x 1.15 = 16.12915 an hour.

    2019-2021 Art. 105(1), p. 120: five times 15 minutes to change clothes;
    Art. 29(10), p. 41: one hour between two offices. Art. 57(1)(g) and (2),
    p. 69: three hours of a driver's authorised travel or custody above
    the ordinary day cost 48.39; two such hours cost 32.26 even if the
    week stays within 36 hours. The caller classifies authorised hours.
    """
    event = OvertimeEvent(_MARCH, hours=Decimal(hours), kind=OvertimeKind.WEEKDAY)
    assert _pay(event) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "code", "monthly", "paid"),
    [
        pytest.param("FUNZIONARI_EQ", "posizione_eq", "1000", "175.06", id="position"),
        pytest.param("ISTRUTTORI", "differenziale", "57.69", "165.90", id="grade"),
        pytest.param(
            "ISTRUTTORI",
            "assegno_personale_riassorbibile",
            "57.69",
            "165.90",
            id="personal-allowance",
        ),
        pytest.param("ISTRUTTORI", "ria", "40", "161.29", id="ria"),
    ],
)
def test_overtime_hour_of_a_worker_with_personal_pay(
    level: str, code: str, monthly: str, paid: str
) -> None:
    """Arts. 32(4), p. 43, and 74(2)(b), pp. 94-95: ten hours at 1.15.

    Differentials and personal allowances are in the hour: (2,019.63 + 57.69)
    x 13/12/156 x 11.5 = 165.90. RIA and position pay are of letter c), out of
    it: 2,019.63 gives 161.29. A position holder is paid overtime for the
    elections (2022-2024 art. 17(1)(c), p. 27): 2,192.02 gives 175.06.
    """
    assert _personal(
        OvertimeEvent(_MARCH, hours=Decimal(10), kind=OvertimeKind.WEEKDAY),
        code,
        monthly,
        level,
    ) == Decimal(paid)


@pytest.mark.parametrize("code", ["differenziale", "ria", "posizione_eq"])
def test_shift_hour_holds_the_whole_individual_pay(code: str) -> None:
    """Art. 25(5), p. 36, on letter c) of art. 74(2), p. 95, with 100.00 a month.

    Eight hours by day: 2,119.63 / 156 x 10% x 8 = 10.87, not 10.36.
    """
    shift = ShiftWorkEvent(_MARCH, hours=Decimal(8), kind=ShiftKind.DAY)
    assert _personal(shift, code, "100") == Decimal("10.87")


@pytest.mark.parametrize(
    ("code", "paid"), [("differenziale", "21.74"), ("ria", "20.71")]
)
def test_ordinary_holiday_hour_leaves_the_ria_out(code: str, paid: str) -> None:
    """Art. 26(1), p. 37, on letter b), with 100.00 a month: eight hours at 20%.

    2,119.63 / 156 x 20% x 8 = 21.74; without the element 20.71.
    """
    work = HolidayWorkEvent(
        _EASTER_MONDAY, hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
    )
    assert _personal(work, code, "100") == Decimal(paid)
