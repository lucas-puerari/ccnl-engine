"""The pay of the three domestic work files against the signed CCNL.

CCNL lavoro domestico of 28 October 2025 (Assindatcolf PDF, sha256
122ca6a72196a835976abac7fb988dc1502973941d52891a546512347fdc9dcf).  Level BS
in 2026, the "retribuzione globale di fatto" (chiarimento a verbale 5: "ivi
incluse le indennità di vitto e alloggio") and the hourly pay, the monthly
one x 12 / 52 / weekly hours (chiarimento 1):

- convivente, 54 hours: 1053.39 + 199.80 = 1253.19, 5.35551 an hour;
- convivente of art. 14 c. 2, 30 hours: 737.39 + 199.80 = 937.19, 7.20915;
- non convivente, 40 hours: 7.45 an hour, 1291.33 a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import (
    BoardLodgingEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    LeaveBucket,
    LeaveTakenEvent,
    MealIndennityEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"
_DAY = date(2026, 3, 10)
_SUNDAY = date(2026, 3, 8)


def _event_pay(result: PeriodResult) -> Decimal:
    """Return the sum of the items the events of the run post.

    Returns:
        The total of the items whose id names an event.
    """
    return sum((i.amount for i in result.pay_items if "_evt" in i.item_id), Decimal(0))


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.parametrize(
    ("ccnl_id", "level", "minimum"),
    [
        (_LIVE_IN, "A", "908.10"),
        (_LIVE_IN, "AS", "958.55"),
        (_LIVE_IN, "B", "983.16"),
        (_LIVE_IN, "BS", "1053.39"),
        (_LIVE_IN, "C", "1123.63"),
        (_LIVE_IN, "CS", "1193.84"),
        (_LIVE_IN, "D", "1404.51"),
        (_LIVE_IN, "DS", "1474.73"),
        (_REDUCED, "B", "702.25"),
        (_REDUCED, "BS", "737.39"),
        (_REDUCED, "C", "814.60"),
        (_HOURLY, "A", "1128.40"),
        (_HOURLY, "AS", "1171.73"),
        (_HOURLY, "B", "1215.07"),
        (_HOURLY, "BS", "1291.33"),
        (_HOURLY, "C", "1362.40"),
        (_HOURLY, "CS", "1438.67"),
        (_HOURLY, "D", "1658.80"),
        (_HOURLY, "DS", "1728.13"),
    ],
)
def test_the_minimum_of_the_2026_table(ccnl_id: str, level: str, minimum: str) -> None:
    """Tables A and B a month; Table C an hour x 40 x 52 / 12 (7.45: 1291.33).

    Table C: 6.51, 6.76, 7.01, 7.45, 7.86, 8.30, 9.57 and 9.97 an hour.
    The table is the one signed with the minutes of 11 February 2026 (art. 38
    c. 2) and published by the Ministero del Lavoro; the printed CCNL has
    702.35 for level B of Table B, against its 702.25.
    """
    result = domestic_month(ccnl_id, level, 3)

    assert _items(result, "base_salary_earning") == [Decimal(minimum)]


@pytest.mark.parametrize("level", ["D", "DS"])
@pytest.mark.census("lavoro-domestico-convivente")
def test_levels_d_and_ds_add_the_function_allowance(level: str) -> None:
    """Table A: 207.69 a month; board and lodging in kind is not paid."""
    assert _items(domestic_month(_LIVE_IN, level, 3), "fixed_allowance_earning") == [
        Decimal("207.69")
    ]


@pytest.mark.parametrize(
    ("ccnl_id", "level", "role", "amount"),
    [
        (_LIVE_IN, "BS", "baby_sitter_under_6", "138.54"),
        (_REDUCED, "BS", "baby_sitter_under_6", "97.06"),
        (_HOURLY, "BS", "baby_sitter_under_6", "145.60"),
        (_LIVE_IN, "CS", "assistenza_piu_non_autosufficienti", "119.66"),
        (_HOURLY, "CS", "assistenza_piu_non_autosufficienti", "121.33"),
        (_LIVE_IN, "BS", "certificazione_uni_11766", "30.27"),
        (_REDUCED, "BS", "certificazione_uni_11766", "30.27"),
        (_HOURLY, "BS", "certificazione_uni_11766", "30.27"),
    ],
)
def test_the_allowances_of_art_34(
    ccnl_id: str, level: str, role: str, amount: str
) -> None:
    """Art. 34 cc. 3, 4 and 7, Tables H, I and L.

    By the hour 0.84 and 0.70: x 40 x 52 / 12 = 145.60 and 121.33.
    """
    result = domestic_month(ccnl_id, level, 3, roles=frozenset({role}))

    assert result.period_gross - domestic_month(ccnl_id, level, 3).period_gross == (
        Decimal(amount)
    )


@pytest.mark.parametrize(
    ("ccnl_id", "kind", "amount"),
    [
        (_LIVE_IN, OvertimeKind.WEEKDAY, "13.39"),
        (_LIVE_IN, OvertimeKind.NIGHT, "16.07"),
        (_LIVE_IN, OvertimeKind.HOLIDAY, "17.14"),
        (_LIVE_IN, OvertimeKind.SUNDAY, "17.14"),
        (_LIVE_IN, OvertimeKind.NIGHT_SUNDAY, "17.14"),
        (_LIVE_IN, OvertimeKind.NIGHT_HOLIDAY, "17.14"),
        (_LIVE_IN, OvertimeKind.REST_DAY, "15.00"),
        (_REDUCED, OvertimeKind.SUPPLEMENTARY, "14.42"),
        (_REDUCED, OvertimeKind.WEEKDAY, "18.02"),
        (_REDUCED, OvertimeKind.NIGHT, "21.63"),
        (_REDUCED, OvertimeKind.HOLIDAY, "23.07"),
        (_REDUCED, OvertimeKind.SUNDAY, "23.07"),
        (_REDUCED, OvertimeKind.NIGHT_SUNDAY, "23.07"),
        (_REDUCED, OvertimeKind.NIGHT_HOLIDAY, "23.07"),
        (_REDUCED, OvertimeKind.REST_DAY, "20.19"),
        (_HOURLY, OvertimeKind.SUPPLEMENTARY, "17.14"),
        (_HOURLY, OvertimeKind.WEEKDAY, "18.63"),
        (_HOURLY, OvertimeKind.NIGHT, "22.35"),
        (_HOURLY, OvertimeKind.HOLIDAY, "23.84"),
        (_HOURLY, OvertimeKind.SUNDAY, "23.84"),
        (_HOURLY, OvertimeKind.NIGHT_SUNDAY, "23.84"),
        (_HOURLY, OvertimeKind.NIGHT_HOLIDAY, "23.84"),
    ],
)
def test_two_hours_beyond_the_week(
    ccnl_id: str, kind: OvertimeKind, amount: str
) -> None:
    """Two hours at the hourly global pay x 1.25, 1.50 or 1.60 (art. 15 c. 3).

    Inside the written arrangement of art. 14 c. 2 the hours are plain; in
    the 12 hours of rest that are not Sunday x 1.40 (art. 13 c. 2):
    2 x 5.35551 x 1.40 = 15.00.  By night on a holiday or a Sunday the clause
    does not choose between 50% and 60%: 60% is the reading taken (at 50% the
    three amounts would be 16.07, 21.63 and 22.35).  The CCNL has no clause on
    the hours of a part-timer up to 40 a week: 15% by D.Lgs. 81/2015 art. 6
    c. 2, 2 x 7.45 x 1.15 = 17.14 (14.90 on the plain hour).
    """
    event = OvertimeEvent(_DAY, Decimal(2), kind=kind)

    assert _event_pay(domestic_month(ccnl_id, "BS", 3, event)) == Decimal(amount)


@pytest.mark.census("lavoro-domestico-non-convivente")
def test_the_extra_hours_of_a_part_timer_stay_in_the_tfr_base() -> None:
    """Five hours, 25 a week: 5 x 7.45 x 1.15 = 42.84 and 42.84 / 13.5 of TFR.

    TFR (7.45 x 25 x 52 / 12 + 42.84) / 13.5 = 62.96 against 59.78 without
    the hours.  The law calls the 15% "comprensiva" of its effect on deferred
    pay (D.Lgs. 81/2015 art. 6 c. 2): on that reading the TFR stays at 59.78.
    """
    event = OvertimeEvent(_DAY, Decimal(5), kind=OvertimeKind.SUPPLEMENTARY)
    week = Decimal(25)

    plain = domestic_month(_HOURLY, "BS", 3, weekly_hours=week)
    extra = domestic_month(_HOURLY, "BS", 3, event, weekly_hours=week)

    assert _event_pay(extra) == Decimal("42.84")
    assert _items(plain, "tfr_accrual_item") == [Decimal("59.78")]
    assert _items(extra, "tfr_accrual_item") == [Decimal("62.96")]


@pytest.mark.census("lavoro-domestico-non-convivente")
def test_the_hours_from_the_41st_to_the_44th_add_a_tenth() -> None:
    """Art. 15 c. 4: 2 x 7.45 x 1.10 = 16.39."""
    event = OvertimeEvent(_DAY, Decimal(2), weekly_hours_before=Decimal(40))

    assert _event_pay(domestic_month(_HOURLY, "BS", 3, event)) == Decimal("16.39")


@pytest.mark.parametrize(
    ("ccnl_id", "event", "amount"),
    [
        (_LIVE_IN, "night", "4.28"),
        (_REDUCED, "night", "5.77"),
        (_HOURLY, "night", "5.96"),
        (_LIVE_IN, "sunday", "12.85"),
        (_REDUCED, "sunday", "17.30"),
        (_HOURLY, "sunday", "17.88"),
        (_LIVE_IN, "holiday", "34.27"),
        (_REDUCED, "holiday", "46.14"),
        (_HOURLY, "holiday", "47.68"),
    ],
)
def test_four_ordinary_hours_by_night_on_sunday_and_on_a_holiday(
    ccnl_id: str, event: str, amount: str
) -> None:
    """Four hours at the hourly global pay.

    Night 20% (art. 14 c. 6); Sunday 60%, the hours offset by as many of
    unpaid rest (art. 13 c. 4); a holiday the hours and 60% on top of the
    pay of the day (art. 16 c. 3): 4 x 5.35551 x 1.60 = 21.42 + 12.85.
    """
    hours = Decimal(4)
    events: dict[str, WorkEvent] = {
        "night": NightShiftEvent(_DAY, hours=hours),
        "sunday": HolidayWorkEvent(_SUNDAY, hours=hours, kind=HolidayWorkKind.SUNDAY),
        "holiday": HolidayWorkEvent(_DAY, hours=hours),
    }

    assert _event_pay(domestic_month(ccnl_id, "BS", 3, events[event])) == (
        Decimal(amount)
    )


@pytest.mark.parametrize(
    ("ccnl_id", "amount"),
    [(_LIVE_IN, "48.20"), (_REDUCED, "36.05"), (_HOURLY, "49.67")],
)
def test_a_holiday_on_sunday_pays_a_twenty_sixth(ccnl_id: str, amount: str) -> None:
    """Art. 16 c. 4, 4 October 2026: 1253.19 / 26, 937.19 / 26, 1291.33 / 26."""
    assert _items(domestic_month(ccnl_id, "BS", 10), "fixed_allowance_earning") == [
        Decimal(amount)
    ]


@pytest.mark.parametrize(
    ("ccnl_id", "worker", "employer"),
    [
        (_LIVE_IN, "4.68", "9.36"),
        (_REDUCED, "2.60", "5.20"),
        (_HOURLY, "3.47", "6.93"),
    ],
)
def test_the_assistance_contribution_by_the_hour(
    ccnl_id: str, worker: str, employer: str
) -> None:
    """Art. 54 c. 2: 0.06 an hour, 0.02 of the worker; 234, 130 and 173.33 hours."""
    paid = {
        i.item_id.split("_2026")[0]: i.amount
        for i in domestic_month(ccnl_id, "BS", 3).pay_items
    }

    assert paid["assistance_employee"] == Decimal(worker)
    assert paid["assistance_employer"] == Decimal(employer)


@pytest.mark.census("lavoro-domestico-convivente-orario-ridotto")
def test_the_reduced_week_pays_the_whole_table_and_the_whole_board() -> None:
    """Art. 14 c. 2: 20 of 30 hours, still 737.39 and board and lodging 199.80."""
    week = Decimal(20)
    march = domestic_month(_REDUCED, "BS", 3, weekly_hours=week)
    thirteenth = domestic_month(
        _REDUCED,
        "BS",
        12,
        weekly_hours=week,
        run=PayrollRun.thirteenth(2026, 12),
    )

    assert march.period_gross == Decimal("737.39")
    assert thirteenth.period_gross == Decimal("937.19")


@pytest.mark.parametrize("ccnl_id", [_LIVE_IN, _REDUCED])
def test_the_days_without_board_and_lodging_pay_its_value(ccnl_id: str) -> None:
    """Table F: 2.33 + 2.33 + 2.00 = 6.66 a day, 66.60 in ten days of ferie.

    Art. 17 c. 7; the same for a suspension by the employer (art. 18 c. 1)
    and the marriage leave (art. 24 c. 2).
    """
    ferie = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(8))
    taken = domestic_month(ccnl_id, "BS", 3, ferie)
    away = domestic_month(ccnl_id, "BS", 3, ferie, BoardLodgingEvent(_DAY, 10))

    assert away.period_gross - taken.period_gross == Decimal("66.60")


@pytest.mark.census("lavoro-domestico-non-convivente")
def test_twelve_meals_not_given_pay_their_value() -> None:
    """Art. 14 c. 8, Table F: 12 x 2.33 = 27.96."""
    meals = MealIndennityEvent(_DAY, 12)

    assert _event_pay(domestic_month(_HOURLY, "BS", 3, meals)) == Decimal("27.96")


@pytest.mark.parametrize("ccnl_id", [_LIVE_IN, _REDUCED, _HOURLY])
def test_a_run_of_2027_waits_for_its_table(ccnl_id: str) -> None:
    """Arts. 38 and 55 c. 1: the 2027 minimi are not published yet.

    The run of January 2027 names the limitation among its blockers and is
    not payable; that of December 2026 does not carry it.
    """
    waiting = "annual_minimi_not_updated"
    january = domestic_month(ccnl_id, "BS", 1, year=2027)
    december = domestic_month(ccnl_id, "BS", 12)

    assert waiting in {limitation.variant for limitation in january.limitations}
    assert f"{ccnl_id}/{waiting}" in {blocker.detail for blocker in january.blockers}
    assert not january.is_payable
    assert waiting not in {limitation.variant for limitation in december.limitations}
