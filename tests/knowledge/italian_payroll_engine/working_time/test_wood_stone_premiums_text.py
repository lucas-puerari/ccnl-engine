"""2014 signed CCNL PDF p. 32, arts. 29 and 29 bis, January 2026.

Wood D minimum EUR 1,639.71 / 174 hours; stone 5 EUR 1,718.71 / 174.
Eight ordinary night hours earn respectively 35%/25% in wood and
50%/18% in stone (nonshift/shift): EUR 26.39/18.85 and 39.51/14.22.
Eight holiday hours earn the hour plus 40%/50%: wood EUR 75.39 +
EUR 30.16 = 105.55; stone EUR 118.53.
Eight wood weekday overtime hours earn the hour plus 28%: EUR 96.50.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_DAY = date(2026, 1, 15)


def _difference(level: str, event: WorkEvent) -> Decimal:
    employer = EmployerProfile(
        headcount=Headcount(20), subsector="legno" if level == "D" else "lapidei"
    )

    def gross(*events: WorkEvent) -> Decimal:
        return commercio_run(
            *events,
            month=1,
            employer=employer,
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code=level,
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        ).period_gross

    return gross(event) - gross()


@pytest.mark.parametrize(
    ("level", "premium"),
    [("D", "26.39"), ("5", "39.51")],
)
def test_ordinary_night(level: str, premium: str) -> None:
    """Art. 29: wood 35%; art. 29 bis: stone nonshift 50%."""
    event = NightShiftEvent(_DAY, hours=Decimal(8))
    assert _difference(level, event) == Decimal(premium)


@pytest.mark.parametrize(
    ("level", "premium"),
    [("D", "18.85"), ("5", "14.22")],
)
def test_rotating_night(level: str, premium: str) -> None:
    """Art. 29: wood 25%; art. 29 bis: stone rotating shift 18%."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT)
    assert _difference(level, event) == Decimal(premium)


@pytest.mark.parametrize(
    ("level", "gross"),
    [("D", "105.55"), ("5", "118.53")],
)
def test_worked_holiday(level: str, gross: str) -> None:
    """Art. 29 and 29 bis: 40% wood and 50% stone plus the hours."""
    event = HolidayWorkEvent(date(2026, 1, 6), hours=Decimal(8))
    assert _difference(level, event) == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "gross"),
    [("D", "105.55"), ("5", "118.53")],
)
def test_sunday_on_weekly_rest(level: str, gross: str) -> None:
    """Arts. 29/29 bis: Sunday on the weekly rest day is festive work."""
    event = HolidayWorkEvent(
        date(2026, 1, 18), hours=Decimal(8), kind=HolidayWorkKind.REST_DAY
    )
    assert _difference(level, event) == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "half"),
    [("D", "819.86"), ("5", "859.36")],
)
def test_forty_hour_week_half_time(level: str, half: str) -> None:
    """Arts. 27/27 bis, PDF pp. 30-31: 40 hours; 20 hours is one half.

    EUR 1639.71 / 2 = 819.855; EUR 1718.71 / 2 = 859.355.
    """
    result = commercio_run(
        month=1,
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(
            headcount=Headcount(20), subsector="legno" if level == "D" else "lapidei"
        ),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert any(
        item.item_id.startswith("base_salary") and item.amount == Decimal(half)
        for item in result.pay_items
    )


@pytest.mark.parametrize("level", ["D", "5"])
def test_ordinary_sunday_with_rest_elsewhere_is_not_festive(level: str) -> None:
    """Arts. 29/29 bis, p. 32 exclude ordinary Sunday with another rest day.

    Eight ordinary hours are in the monthly salary; unlike weekly-rest
    work they earn no 40% wood or 50% stone festive supplement.
    """
    event = HolidayWorkEvent(
        date(2026, 1, 18), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
    )
    assert _difference(level, event) == Decimal(0)


def test_stone_festive_work_with_compensatory_rest() -> None:
    """Art. 29 bis p. 32: 1718.71 / 174 * 8 * 12% = EUR 9.48.

    This is holiday work with a replacement rest, not an ordinary Sunday
    whose contractual rest is scheduled on another day.
    """
    event = HolidayWorkEvent(
        date(2026, 1, 6),
        hours=Decimal(8),
        kind=HolidayWorkKind.HOLIDAY_COMPENSATORY_REST,
    )
    assert _difference("5", event) == Decimal("9.48")


def test_ordinary_saturday_is_only_wood() -> None:
    """Signed 2014 arts. 27/27 bis pp. 30-31: wood alone gets 8%.

    Four ordinary hours: wood D 1639.71 / 174 * 4 * .08 = EUR 3.02.
    Stone 5 loses the former EUR 3.95 premium; no stone band is derived.
    """
    event = HolidayWorkEvent(
        date(2026, 1, 17), hours=Decimal(4), kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )
    assert _difference("D", event) == Decimal("3.02")
    with pytest.raises(MissingRuleError):
        _difference("5", event)
    stone = HolidayWorkEvent(
        date(2026, 1, 17),
        hours=Decimal(4),
        kind=HolidayWorkKind.SATURDAY_SIXTH_DAY,
        supplement_amount=Decimal(0),
    )
    assert _difference("5", stone) == Decimal(0)


@pytest.mark.parametrize(("level", "premium"), [("D", "2.26"), ("5", "0")])
def test_no_sixth_day_event_has_no_ordinary_saturday_premium(
    level: str, premium: str
) -> None:
    """Arts. 27/27 bis pp. 30-31: the caller supplies the six-day work fact.

    Without that event, neither sector earns the ordinary Saturday premium;
    three wood hours at 1639.71 / 174 * .08 earn EUR 2.26.
    """
    employer = EmployerProfile(
        headcount=Headcount(20), subsector="legno" if level == "D" else "lapidei"
    )
    baseline = commercio_run(
        month=1,
        employer=employer,
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    ).period_gross
    assert baseline == (Decimal("1639.71") if level == "D" else Decimal("1718.71"))
    if level == "D":
        event = HolidayWorkEvent(
            date(2026, 1, 17), hours=Decimal(3), kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
        )
        assert _difference(level, event) == Decimal(premium)


def test_wood_fifth_ordinary_saturday_hour_is_not_paid_as_ordinary() -> None:
    """Art. 27 p. 31 caps ordinary Saturday at four hours in a six-day week.

    Five hours wrongly earned EUR 3.77 at 8% before the cap was enforced;
    the caller separates the excess hour by its actual overtime classification.
    """
    event = HolidayWorkEvent(
        date(2026, 1, 17), hours=Decimal(5), kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )
    with pytest.raises(InvalidInputError, match="exceed the band limit of 4"):
        _difference("D", event)


def test_stone_sixth_day_overtime() -> None:
    """Art. 29 bis: (1718.71 / 174) * (2 * 1.28 + 2 * 1.50).

    Rounded hour tiers: EUR 25.29 + EUR 29.63 = EUR 54.92.
    """
    event = OvertimeEvent(
        date(2026, 1, 17),
        hours=Decimal(4),
        kind=OvertimeKind.SATURDAY,
        daily_hours_before=Decimal(0),
    )
    assert _difference("5", event) == Decimal("54.92")


def test_stone_night_holiday_overtime_uses_one_premium() -> None:
    """Art. 29 bis: the higher 50% absorbs 28% overtime and 50% night.

    One hour at EUR 1718.71 / 174 x 1.50 pays EUR 14.82, not
    EUR 17.58 at the incorrectly combined 78% rate.
    """
    event = OvertimeEvent(
        date(2026, 1, 6), hours=Decimal(1), kind=OvertimeKind.NIGHT_HOLIDAY
    )
    assert _difference("5", event) == Decimal("14.82")


def test_wood_first_four_extra_weekday_hours() -> None:
    """Art. 27 p. 31: EUR 1639.71 / 174 * 4 * 1.25 = EUR 47.12."""
    event = OvertimeEvent(_DAY, hours=Decimal(4), weekly_hours_before=Decimal(40))
    assert _difference("D", event) == Decimal("47.12")


def test_wood_after_forty_four_weekday_hours() -> None:
    """Art. 29 p. 32: EUR 1639.71 / 174 * 2 * 1.28 = EUR 24.12."""
    event = OvertimeEvent(_DAY, hours=Decimal(2), weekly_hours_before=Decimal(44))
    assert _difference("D", event) == Decimal("24.12")


def test_stone_ordinary_overtime_does_not_take_wood_tier() -> None:
    """Art. 29 bis p. 32: EUR 1718.71 / 174 * 4 * 1.28 = EUR 50.57."""
    event = OvertimeEvent(_DAY, hours=Decimal(4), weekly_hours_before=Decimal(40))
    assert _difference("5", event) == Decimal("50.57")


def test_wood_night_holiday_overtime_sixty_percent() -> None:
    """Signed art. 29 p. 32: 'lavoro straordinario festivo notturno 60%'.

    One D hour, EUR 1639.71 / 174 * 1.60 = EUR 15.08, formerly
    EUR 14.14 at the default 50%; not the stone art. 29 bis rate.
    """
    event = OvertimeEvent(
        date(2026, 1, 6), hours=Decimal(1), kind=OvertimeKind.NIGHT_HOLIDAY
    )
    assert _difference("D", event) == Decimal("15.08")
    assert _difference("5", event) == Decimal("14.82")


def test_wood_night_hours_41_to_44_declared_reading() -> None:
    """Arts. 27/29 pp. 31-32: 41-44 are 25%, not 'straordinario'.

    DECLARED worker-favourable reading: night work at that threshold
    takes the 50% night-overtime band (EUR 14.14 per D hour) instead of
    the 35% ordinary night band (EUR 12.72): EUR 1.42 difference.
    Caller must identify the night and weekly hours actually worked.
    """
    event = OvertimeEvent(
        _DAY,
        hours=Decimal(1),
        kind=OvertimeKind.NIGHT,
        weekly_hours_before=Decimal(40),
    )
    assert _difference("D", event) == Decimal("14.14")


def test_stone_sixth_day_two_hour_boundary() -> None:
    """Art. 29 bis p. 32: two hours at 28%, third hour at 50%."""

    def sixth(hours: int) -> Decimal:
        return _difference(
            "5",
            OvertimeEvent(
                date(2026, 1, 17),
                hours=Decimal(hours),
                kind=OvertimeKind.SATURDAY,
                daily_hours_before=Decimal(0),
            ),
        )

    assert sixth(2) == Decimal("25.29")
    assert sixth(3) == Decimal("40.10")


def test_wood_weekly_event_crosses_hour_forty_four() -> None:
    """Arts. 27/29 pp. 31-32: hour 44 at 25%, hour 45 at 28%."""
    assert _difference(
        "D", OvertimeEvent(_DAY, hours=Decimal(2), weekly_hours_before=Decimal(43))
    ) == Decimal("23.84")


def test_stone_night_boundary_requires_caller_hours() -> None:
    """Art. 29 bis p. 32: 21-23 has one night hour, 22-06 has eight.

    Events carry a count rather than clock endpoints; the caller identifies
    the 22-23 hour. Without a night event the monthly salary is unchanged.
    """
    assert _difference("5", NightShiftEvent(_DAY, hours=Decimal(1))) == Decimal("4.94")
    assert _difference("5", NightShiftEvent(_DAY, hours=Decimal(8))) == Decimal("39.51")


def test_rotating_shift_partial_night_requires_caller_hours() -> None:
    """Arts. 29/29 bis p. 32: daytime hours have no night supplement.

    For 18-02 the caller declares four hours after 22 rather than all eight.
    No shift-night event means no night premium; daytime wages remain monthly.
    """
    assert _difference(
        "D", ShiftWorkEvent(_DAY, hours=Decimal(4), kind=ShiftKind.NIGHT)
    ) == Decimal("9.42")
    assert _difference(
        "5", ShiftWorkEvent(_DAY, hours=Decimal(4), kind=ShiftKind.NIGHT)
    ) == Decimal("7.11")


@pytest.mark.parametrize("level", ["D", "5"])
def test_no_declared_night_hours_have_no_night_pay(level: str) -> None:
    """Arts. 29/29 bis p. 32: no stated night hours, no night supplement."""
    result = commercio_run(
        month=1,
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(
            headcount=Headcount(20), subsector="legno" if level == "D" else "lapidei"
        ),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert not any(
        item.kind in {"night_shift", "shift_work"} for item in result.pay_items
    )


def test_wood_sunday_rest_fact_changes_festive_pay() -> None:
    """Art. 29 p. 32: Sunday with another rest day is ordinary, else 40%."""
    sunday = date(2026, 1, 18)
    assert _difference(
        "D", HolidayWorkEvent(sunday, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY)
    ) == Decimal(0)
    assert _difference("D", HolidayWorkEvent(sunday, hours=Decimal(8))) == Decimal(
        "105.55"
    )


def test_wood_weekday_overtime() -> None:
    """Art. 29: 8 * (1639.71 / 174) * 1.28 = EUR 96.50."""
    assert _difference("D", OvertimeEvent(_DAY, hours=Decimal(8))) == Decimal("96.50")
