"""Portieri Confedilizia: the month of the profiles paid by the hour.

Agreement of 30 October 2025.  Art. 122 cc. 1 and 3 (PDF pp. 74-75) for the
profiles B and art. 124 cc. 3-4 (p. 75) for D2 and D4: "una retribuzione oraria
proporzionata alle ore di lavoro effettivo", the amounts "riportati al valore
orario, utilizzando il coefficiente 173 [...] e moltiplicati per le ore da
retribuire".  The hourly values are printed under tables B and D (pp. 10 and 12).
Art. 79 c. 3 b (p. 56): a holiday gives "1/6 della normale retribuzione
settimanale"; art. 81 c. 3 (p. 57): the ferie, "una retribuzione corrispondente a
quella che percepirebbe se prestasse servizio".

2026 for a week of 40 hours on five days: February has 20 days, 160 hours; March
22, 176 hours; April 21, 168 hours, with Easter Monday and Saturday the 25th, 40 / 6
hours each, 13.33.  An hour of a B4 is 7.759 and of its two scatti 27.68 / 173.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_DOWN, Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    LeaveBucket,
    LeaveHours,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_TWENTY = WeeklyHours(Decimal(20))
_FORTY = WeeklyHours(Decimal(40))
_THREE_DAYS = WorkPattern(weekday_hours=tuple(map(Decimal, (8, 8, 4, 0, 0, 0, 0))))
_TABLES = {
    "B1": ("1519.10 1549.48 1580.47", "8.780 8.956 9.135"),
    "B2": ("1444.24 1473.12 1502.58", "8.348 8.515 8.685"),
    "B3": ("1441.76 1470.59 1500.00", "8.333 8.500 8.670"),
    "B4": ("1342.34 1369.19 1396.57", "7.759 7.914 8.072"),
    "B5": ("1264.51 1289.80 1315.60", "7.309 7.455 7.604"),
    "D2": ("1438.58 1467.35 1496.70", "8.315 8.481 8.651"),
}


@pytest.mark.parametrize("level", _TABLES)
def test_the_printed_hours_are_cut_to_the_third_decimal(level: str) -> None:
    """The eighteen hourly values of pp. 10 and 12, from the monthly ones."""
    monthly, hourly = (row.split() for row in _TABLES[level])

    cut = [
        (Decimal(m) / 173).quantize(Decimal("0.001"), rounding=ROUND_DOWN)
        for m in monthly
    ]

    assert cut == [Decimal(h) for h in hourly]


@pytest.mark.parametrize(
    ("level", "base", "scatti"),
    [
        ("B1", "1592.11", "36.27"),
        ("B2", "1513.77", "32.64"),
        ("B3", "1511.05", "32.64"),
        ("B4", "1406.97", "29.01"),
        ("B5", "1325.37", "21.76"),
        ("D2", "1507.79", "20.96"),
        ("D4", "1507.79", "20.96"),
    ],
)
def test_the_hours_of_april(level: str, base: str, scatti: str) -> None:
    """181.33 hours: 168 and a sixth of the week for each of two holidays."""
    result = month(level, 4)

    assert item(result, "base_salary") == Decimal(base)
    assert item(result, "seniority") == Decimal(scatti)


@pytest.mark.parametrize(
    ("number", "base", "scatti"),
    [(2, "1241.44", "25.60"), (3, "1365.58", "28.16")],
    ids=["february", "march"],
)
def test_the_month_follows_its_days(number: int, base: str, scatti: str) -> None:
    """160 hours of a B4 in February and 176 in March, without a holiday."""
    result = month("B4", number)

    assert item(result, "base_salary") == Decimal(base)
    assert item(result, "seniority") == Decimal(scatti)
    (told,) = [i for i in result.issues if i.code == "hourly_pay_hours_counted"]
    assert told.blocks is False


@pytest.mark.parametrize("patron", ["12-07", "04-15", None])
def test_the_patron_saint(patron: str | None) -> None:
    """On Wednesday 15 April: 160 hours and three holidays, 180 x 7.759."""
    result = month("B4", 4, patron=patron)

    paid = "1396.62" if patron == "04-15" else "1406.97"
    assert item(result, "base_salary") == Decimal(paid)


def test_a_week_of_six_days() -> None:
    """April has 26 days of 6.67 hours, two of them holidays: 24 x 40/6 = 160.

    With the two holidays 173.33 hours: 7.759 x 173.33 = 1,344.89.
    """
    result = month("B4", 4, full_time_week_days=6)

    assert item(result, "base_salary") == Decimal("1344.89")


@pytest.mark.parametrize(
    ("pattern", "base"),
    [
        (None, "703.48"),
        (
            WorkPattern(weekday_hours=tuple(map(Decimal, (8, 8, 4, 0, 0, 0, 0)))),
            "641.41",
        ),
    ],
    ids=["even", "three-days"],
)
def test_a_part_time_of_twenty_hours(pattern: WorkPattern | None, base: str) -> None:
    """Half the hours; or those of Mondays, Tuesdays and Wednesdays.

    Three Mondays and four Tuesdays of 8 hours and five Wednesdays of 4 are 76;
    with two holidays of 3.33 hours, 82.67 x 7.759 = 641.41.
    """
    result = month(
        "B4",
        4,
        weekly_hours=_TWENTY,
        full_time_weekly_hours=_FORTY,
        work_pattern=pattern,
    )

    assert item(result, "base_salary") == Decimal(base)


def test_one_hour_a_week_has_the_printed_value() -> None:
    """A B3 of one hour: 21 fifths and two sixths, 4.5333 x 8.333 = 37.78."""
    result = month(
        "B3", 4, weekly_hours=WeeklyHours(Decimal(1)), full_time_weekly_hours=_FORTY
    )

    assert item(result, "base_salary") == Decimal("37.78")


def test_an_apprentice() -> None:
    """80% of 1,519.10 is 1,215.28, 7.024 an hour: x 181.33 = 1,273.69."""
    result = month(
        "B1",
        4,
        contract_type=Apprentice(0),
        employment_period=EmploymentPeriod(date(2026, 4, 1)),
    )

    assert item(result, "base_salary") == Decimal("1273.69")


@pytest.mark.parametrize(
    ("event", "base"),
    [
        (LeaveTakenEvent(date(2026, 4, 8), LeaveBucket.FERIE, Decimal(6)), "1406.97"),
        (
            AbsenceEvent(
                date(2026, 4, 8), Decimal(16), end_date=date(2026, 4, 9), working_days=2
            ),
            "1282.82",
        ),
        (AbsenceEvent(date(2026, 4, 8), Decimal(3)), "1383.69"),
        (SicknessEpisode("s", date(2026, 4, 1), date(2026, 4, 10)), "920.73"),
        (WorkInjuryEvent(date(2026, 4, 1), date(2026, 4, 20)), "610.37"),
        (MaternityLeaveEvent(date(2026, 4, 1), date(2026, 8, 31)), "0.00"),
        (
            DisabilityPermitEvent(
                (date(2026, 4, 8),), (LeaveHours(date(2026, 4, 9), Decimal(2)),)
            ),
            "1329.38",
        ),
    ],
    ids=["ferie", "two-days", "hours", "sickness", "injury", "maternity", "permits"],
)
def test_the_time_away_leaves_the_hours(event: object, base: str) -> None:
    """The ferie stay in the 181.33 hours of April; the rest leaves them.

    - Two unpaid days: 165.33 hours; three unpaid hours: 178.33;
    - sick from the 1st to the 10th: 14 days left, 112 hours, and the 25th;
    - hurt from the 1st to the 20th: 9 days left, 72 hours, and the 25th;
    - a day and two hours of L. 104: 171.33 hours, the ten of them paid by INPS.
    """
    result = month("B4", 4, event)  # type: ignore[arg-type]

    assert item(result, "base_salary") == Decimal(base)
    assert item(result, "2026-04-regular_evt0_abs") is None


def test_the_hours_of_a_permit_are_paid_by_inps() -> None:
    """Ten hours of (1,342.34 + 27.68) / 173 = 7.9192: 79.19."""
    permit = DisabilityPermitEvent(
        (date(2026, 4, 8),), (LeaveHours(date(2026, 4, 9), Decimal(2)),)
    )

    result = month("B4", 4, permit)

    assert item(result, "2026-04-regular_evt0_inpshours") == Decimal("79.19")


def test_a_permit_on_a_day_without_work() -> None:
    """Saturday 11 April is not a day of a week of five: the run says so."""
    with pytest.raises(InvalidInputError, match="no hours on 2026-04-11"):
        month("B4", 4, DisabilityPermitEvent((date(2026, 4, 11),), ()))


def test_an_absence_with_a_rate() -> None:
    """The absent hours are not paid: there is nothing to deduct at a rate."""
    absence = AbsenceEvent(date(2026, 4, 8), Decimal(3), hourly_rate=Decimal(5))

    with pytest.raises(InvalidInputError, match="without an hourly_rate"):
        month("B4", 4, absence)


@pytest.mark.parametrize(
    ("level", "tfr"), [("B4", "101.40"), ("D2", "105.68")], ids=["b4", "d2"]
)
def test_the_tfr_of_a_sickness_holds_the_pay_not_paid(level: str, tfr: str) -> None:
    """Art. 2120 c. 3 c.c.: sick from 1 to 10 April, seven days left out.

    B4: 920.73 + 18.99 for the days worked, 56 hours of 7.759 = 434.50 and 8.96,
    and the holiday of the 6th, 52.79: 1,435.97 / 13.5 = 106.37, less 0.50% of the
    994.0 of the INPS base.  A D2 has 986.71 + 13.72 + 465.64 + 6.47 + 56.21.
    """
    sick = SicknessEpisode("s", date(2026, 4, 1), date(2026, 4, 10))

    assert item(month(level, 4, sick), "tfr_") == Decimal(tfr)


def test_the_holidays_on_a_sunday_and_in_a_sickness() -> None:
    """A sixth of the week of (1,342.34 + 27.68) / 173: 52.79.

    1 November 2026 is a Sunday; Easter Monday falls in the sickness.
    """
    sick = SicknessEpisode("s", date(2026, 4, 1), date(2026, 4, 10))

    assert item(month("B4", 11), "sunday_holiday") == Decimal("52.79")
    assert item(month("B4", 4, sick), "further_holiday") == Decimal("52.79")


def test_a_hire_inside_the_month() -> None:
    """From 13 April: 14 days, 112 hours, and the 25th, 118.67 x 7.759."""
    result = month("B4", 4, employment_period=EmploymentPeriod(date(2026, 4, 13)))

    assert item(result, "base_salary") == Decimal("920.73")


def test_the_thirteenth_is_a_whole_month() -> None:
    """Art. 130 c. 1: "una mensilità", 1,342.34 and 27.68."""
    result = month("B4", 12, run=PayrollRun.thirteenth(2026, 12))

    assert item(result, "base_salary") == Decimal("1342.34")
    assert item(result, "seniority") == Decimal("27.68")


@pytest.mark.parametrize(
    ("hours", "events", "base", "codes"),
    [
        ("160", (), "1344.89", []),
        (
            "160",
            (LeaveTakenEvent(date(2026, 4, 8), LeaveBucket.FERIE, Decimal(1)),),
            "1344.89",
            ["hourly_pay_leave_in_stated_hours"],
        ),
        ("180", (), "1500.07", []),
    ],
    ids=["fewer", "with-ferie", "more"],
)
def test_the_hours_the_caller_states(
    hours: str, events: tuple[LeaveTakenEvent, ...], base: str, codes: list[str]
) -> None:
    """They take the place of the 168 of April; the two holidays are added."""
    stated = PeriodFacts(
        events=events, ordinary_hours_worked=ContributableHours(Decimal(hours))
    )

    result = month("B4", 4, facts=stated)

    assert item(result, "base_salary") == Decimal(base)
    assert [i.code for i in result.issues if i.code.startswith("hourly_pay")] == codes


@pytest.mark.parametrize(
    ("number", "base"),
    [(2, "1395.00"), (4, "1511.00"), (7, "1570.00")],
    ids=["feb", "apr", "jul"],
)
def test_inps_counts_the_days_of_the_month(number: int, base: str) -> None:
    """The minimum of 2026, 58.13 a day, on 24, 26 and 27 days, to the euro.

    "Numero dei giorni retribuiti nel mese" by week (UniEmens, technical document
    4.33, p. 55): the Mondays to Saturdays, four weeks of six in February.
    """
    result = month("B4", number)
    (inps,) = [d.inputs for d in result.decisions if d.capability == "inps_employee"]

    assert inps["base"] == Decimal(base)
