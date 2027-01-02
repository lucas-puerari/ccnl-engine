"""Autoferrotranvieri: the hour, the premiums and the trasferta, March 2026.

AMT compilation.  Art. 15 of 1976 (PDF p. 9): the day is the month over 30 and
the hour the day over the daily hours, a sixth of the week: 39 hours give 195.
Art. 11 of 1980 (p. 29): overtime 10% and festive work 20%, on the hourly quota
with the ratei of the 13th and 14th (x 14 / 12).  Night work is 20% in rotating
shifts and 30% outside from 1 January 1984: the compilation still prints 10%
and 15%, the note closing art. 17 of the Testo unico (CNEL deposit 735) raises
them: "dal 10% al 20% [...] dal 15% al 30%".  Art. 20 c. 3 and 11 (pp. 10-11):
shares of the daily pay.  Art. 20/B (pp. 11-12): 13.27, 26.55 and 39.82.

Parameter 140: retribuzione normale 1,597.65.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("autoferrotranvieri-internavigatori")

_DAY = date(2026, 3, 10)


def _run(
    event: WorkEvent,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    subsector: str | None = None,
    month: int = 3,
    level: str = "140",
    **worker: object,
) -> PeriodResult:
    return commercio_run(
        event,
        month=month,
        ccnl_id="autoferrotranvieri-internavigatori",
        level_code=level,
        category=category,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=EmployerProfile(headcount=Headcount(80), subsector=subsector),
        **worker,  # type: ignore[arg-type]
    )


def _premium(result: PeriodResult, capability: str) -> Decimal:
    (decision,) = [
        d
        for d in result.decisions
        if d.capability == capability
        and d.reason_code in {"ccnl_supplement_applied", "ccnl_hourly_rate_derived"}
    ]
    assert decision.amount is not None
    return decision.amount


@pytest.mark.parametrize(
    ("week", "amount"),
    # 4 x 1,597.65 x 14 / 12 / 195 x 1.10, and / 185
    [(None, "42.06"), (37, "44.33")],
    ids=["39-hours", "37-hours"],
)
def test_the_hour_of_a_six_day_week(week: int | None, amount: str) -> None:
    """Art. 15: six days a week."""
    hours = None if week is None else WeeklyHours(Decimal(week))
    result = _run(
        OvertimeEvent(_DAY, Decimal(4)),
        full_time_weekly_hours=hours,
        weekly_hours=hours,
    )

    assert _premium(result, "overtime") == Decimal(amount)


@pytest.mark.parametrize(
    ("event", "capability", "amount"),
    [
        # 6 x 1,597.65 x 14 / 12 / 195 x 30% and x 20%
        (NightShiftEvent(_DAY, hours=Decimal(6)), "night_work", "17.21"),
        (
            ShiftWorkEvent(_DAY, hours=Decimal(6), kind=ShiftKind.NIGHT),
            "shift_work",
            "11.47",
        ),
        # 8 x 1,597.65 x 14 / 12 / 195 x 20%
        (
            HolidayWorkEvent(
                date(2026, 4, 6), hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
            ),
            "holiday_work",
            "15.29",
        ),
    ],
    ids=["night-outside-shifts", "night-in-shifts", "festive"],
)
def test_the_premiums_of_art_11(event: WorkEvent, capability: str, amount: str) -> None:
    """The percentage of the clause on the hour with the ratei."""
    result = _run(event, month=event.event_date.month)

    assert _premium(result, capability) == Decimal(amount)


def _trip(**facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        _DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **facts,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(
    ("subsector", "hours", "night", "dormitory", "amount"),
    [
        (None, 10, False, False, "6.99"),
        (None, 13, True, False, "41.93"),
        (None, 13, True, True, "27.95"),
        ("ferrovie", 8, False, False, "23.29"),
        ("ferrovie", 8, True, True, "27.95"),
        ("navigazione", 9, True, False, "41.93"),
        ("navigazione", 9, True, True, "27.95"),
    ],
    ids=[
        "road-partial",
        "road-whole-night",
        "road-dormitory",
        "rail-whole",
        "rail-dormitory",
        "lake-whole-night",
        "lake-dormitory",
    ],
)
def test_the_diaria_of_the_day(
    subsector: str | None, hours: int, *, night: bool, dormitory: bool, amount: str
) -> None:
    """Art. 20 cc. 3 and 11 (pp. 10-11): the diaria and the overnight quota.

    At parametro 140, 50% of 1,397.65 / 30 plus 10% for "pernottazione con
    dormitorio" is 27.95, rather than 41.93 with the 40% for no dormitory.

    The amounts are frozen (2015 art. 30 A, p. 49): 1,597.65 leaves out the
    rises of 100 (2015), 90 (2022) and 60 euro (March 2025) at parametro 175,
    250 x 140 / 175 = 200.00.
    """
    lodging = {"company_dormitory": True} if dormitory else {}
    event = _trip(hours_away=Decimal(hours), overnight=night, **lodging)
    result = _run(event, subsector=subsector)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("category", "fact", "hours", "amount"),
    [
        (WorkerCategory.IMPIEGATO, "mission_hours", 30, "39.82"),
        (WorkerCategory.OPERAIO, "hours_away", 10, "13.27"),
        (WorkerCategory.OPERAIO, "hours_away", 15, "26.55"),
        (WorkerCategory.OPERAIO, "hours_away", 22, "39.82"),
    ],
    ids=["impiegato", "one-third", "two-thirds", "whole"],
)
def test_the_trasferta_of_anav(
    category: WorkerCategory, fact: str, hours: int, amount: str
) -> None:
    """Art. 20/B, pp. 11-12: a clerk past 21 hours, travelling staff by thirds.

    Part-time clause f (p. 109): "nella stessa misura dei lavoratori a tempo
    pieno" also names arts. 20/B and 21/B.
    """
    event = _trip(overnight=False, **{fact: Decimal(hours)})
    for week in (Decimal(39), Decimal("19.5")):
        result = _run(
            event,
            category,
            "anav",
            weekly_hours=WeeklyHours(week),
            full_time_weekly_hours=WeeklyHours(Decimal(39)),
        )
        assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]


@pytest.mark.parametrize("week", ["39", "19.5"], ids=["full-time", "half-time"])
@pytest.mark.parametrize("night", ["none", "overnight", "dormitory"])
@pytest.mark.parametrize(
    ("subsector", "mode", "hours", "expected"),
    [
        (
            None,
            "continuous",
            "6",
            (("4.79", "23.43", "9.45"), ("5.60", "27.14", "10.98")),
        ),
        (
            "ferrovie",
            "continuous",
            "10.01",
            (("12.78", "31.42", "17.44"), ("14.92", "36.47", "20.31")),
        ),
        (
            "navigazione",
            "non_continuous",
            "14",
            (("6.92", "25.56", "11.58"), ("8.08", "29.63", "13.47")),
        ),
        (
            None,
            "non_continuous",
            "14.01",
            (("12.78", "31.42", "17.44"), ("14.92", "36.47", "20.31")),
        ),
    ],
    ids=["road-9", "rail-24", "navigation-13", "road-24"],
)
@pytest.mark.parametrize("level", ["140", "175"])
def test_the_reduced_diaria(
    level: str,
    subsector: str | None,
    mode: str,
    hours: str,
    expected: tuple[tuple[str, ...], ...],
    night: str,
    week: str,
) -> None:
    """2018 art. 83/A pp. 104-105: "sulla quota giornaliera della retribuzione normale".

    March rates without scatti: (1,597.65 or 1,865.57) x 9/13/24%, plus
    (1,397.65 or 1,615.57) x 0/40/10%, divided by 30 and rounded once. Art. 20 c. 11,
    p. 11 names the night rates; 2015 arts. 30 A and 39 pp. 49 and 59 separate
    frozen travel from the rising reduced diaria. Compilation clause f p. 109
    retains the full amounts at half time. The reported hours are already net
    of the night exclusion: "non sono computabili agli effetti della diaria".
    """
    event = _trip(
        hours_away=Decimal(hours),
        reduced_diaria=mode,
        overnight=night != "none",
        company_dormitory=night == "dormitory",
    )
    result = _run(
        event,
        subsector=subsector,
        level=level,
        weekly_hours=WeeklyHours(Decimal(week)),
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )
    money = expected[("140", "175").index(level)][
        ("none", "overnight", "dormitory").index(night)
    ]
    assert amounts(result, "2026-03-regular_evt0") == [Decimal(money)]


@pytest.mark.parametrize("week", ["39", "19.5"], ids=["full-time", "half-time"])
@pytest.mark.parametrize("night", ["none", "overnight", "dormitory"])
@pytest.mark.parametrize(
    ("level", "hours", "expected"),
    [
        ("140", 10, ("6.99", "25.62", "11.65")),
        ("140", 13, ("23.29", "41.93", "27.95")),
        ("175", 10, ("8.08", "29.62", "13.46")),
        ("175", 13, ("26.93", "48.47", "32.31")),
    ],
)
def test_ordinary_travel_keeps_the_whole_frozen_base(
    level: str, hours: int, expected: tuple[str, ...], night: str, week: str
) -> None:
    """1976 art. 20 pp. 10-11, 2015 art. 30 A p. 49, clause f p. 109.

    Without scatti, (1,397.65 or 1,615.57) / 30 x (15% or 50%, plus 0/40/10%).
    Part-time workers get it "nella stessa misura dei lavoratori a tempo pieno".
    """
    event = _trip(
        hours_away=Decimal(hours),
        overnight=night != "none",
        company_dormitory=night == "dormitory",
    )
    result = _run(
        event,
        level=level,
        weekly_hours=WeeklyHours(Decimal(week)),
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )
    assert amounts(result, "2026-03-regular_evt0") == [
        Decimal(expected[("none", "overnight", "dormitory").index(night)])
    ]


def test_the_reduced_diaria_shares_the_travel_tax_cap_with_the_night() -> None:
    """Art. 83/A c. 3 p. 104 plus art. 20 c. 11 p. 11: 36.47 in total.

    Art. 51 c. 5 TUIR with one reimbursed expense: 30.99 exempt, 5.48 taxable.
    """
    event = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "one",
        hours_away=Decimal(11),
        overnight=True,
        reduced_diaria="continuous",
    )
    result = _run(event, level="175", subsector="ferrovie")
    (decision,) = [d for d in result.decisions if d.capability == "travel_allowance"]

    assert decision.inputs["daily_amount"] == Decimal("36.47")
    assert decision.inputs["exempt_amount"] == Decimal("30.99")
    assert decision.amount == Decimal("5.48")


@pytest.mark.parametrize(
    ("subsector", "mode", "hours", "amount"),
    [
        ("ferrovie", "continuous", "5.99", "0.00"),
        (None, "continuous", "10", "4.79"),
        ("navigazione", "non_continuous", "10", "0.00"),
        ("navigazione", "non_continuous", "10.01", "6.92"),
        ("anav", "continuous", "15", "0.00"),
    ],
    ids=["below-six", "exactly-ten", "split-ten", "split-past-ten", "anav"],
)
def test_the_reduced_diaria_at_the_cutoffs(
    subsector: str | None, mode: str, hours: str, amount: str
) -> None:
    """Art. 83/A pp. 104-105: at least six, but strictly past ten when split.

    At parametro 140, 1,597.65 / 30 x 9% = 4.79, x 13% = 6.92. Art. 21/B
    (CNEL 735, unpaginated) provides a different allowance for ANAV.
    """
    result = _run(
        _trip(hours_away=Decimal(hours), reduced_diaria=mode), subsector=subsector
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]
