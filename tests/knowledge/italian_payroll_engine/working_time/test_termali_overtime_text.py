"""Aziende termali art. 24 (CCNL of 8 October 2024, PDF p. 40): overtime.

The table of maggiorazioni, column "Operai e Int." and "Impiegati": 1) diurno
40% and 40%; 4) nelle festività 50% and 65%; 6) notturno 55% and 65%; 9)
"Lavoro straordinario dei turnisti in aggiunta al lavoro notturno di 8 ore
iniziato alle 22" 50% and 50%, on the shift of 8 hours the run states; any
other night overtime of a turnista is row 6.

The hour is the monthly pay over 173.33: March 2026, level 4 (operaio)
1,581.38 / 173.33 = 9.1235, level 2 (impiegato) 1,909.77 / 173.33 = 11.0181.
The percentages are "sulla quota oraria della retribuzione mensile [...] (e
cioè minimo tabellare, eventuale superminimo, eventuali scatti di anzianità ed
eventuale terzo elemento) più la contingenza" (c. XII): without the EDR of
10.32 the quota is 9.0640 and 10.9586.  Two hours.

Rows 2 "Lavoro festivo (domenica o giorno di riposo compensativo)" 50% and
65% and 3 "Lavoro straordinario festivo oltre le 8 ore" 65% and 90%, on
Sunday 15 March, the day of the weekly rest, ten hours in all:

- ten of overtime: operaio 91.235 + 9.0640 x (8 x 0.50 + 2 x 0.65) = 139.27,
  impiegato 110.181 + 10.9586 x (8 x 0.65 + 2 x 0.90) = 186.89;
- eight of holiday work and two of overtime: 18.247 + 9.0640 x 2 x
  0.65 = 30.03, 22.036 + 10.9586 x 2 x 0.90 = 41.76.

Art. 15, nota a verbale (PDF pp. 31-32): levels 3, 4 and 5 hold impiegati and
operai.  The impiegato of level 4 has the column of the impiegati on the same
quota: day 18.247 + 9.0640 x 2 x 0.40 = 25.50, holiday and night 30.03.

The Sunday of a worker who rests on another day is not lavoro festivo (c. X).
Its overtime is row 1 or 6: ten hours, operaio 91.235 + 9.0640 x 10 x 0.40 =
127.49 by day and x 0.55 = 141.09 at night.  Its ordinary hours take "una
indennità in cifra fissa pari al 10% della quota oraria della paga base e della
contingenza": a superminimo and the EDR are left out.  Eight hours: level 5
(940.47 + 513.32) / 173.33 x 0.80 = 6.71, level 3 (1,155.20 + 516.42) / 173.33 x
0.80 = 7.72.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    Weekday,
    WorkerCategory,
)
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("aziende-termali-federterme")

_HIRED = date(2025, 1, 1)
_SUNDAY = date(2026, 3, 15)
#: The category of the worker of the runs of each level.
_BY_LEVEL = {"4": WorkerCategory.OPERAIO, "2": WorkerCategory.IMPIEGATO}


def _run(
    level: str,
    *events: WorkEvent,
    category: WorkerCategory | None = None,
    elements: tuple[IndividualElement, ...] = (),
    rest: Weekday = Weekday.SUNDAY,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code=level,
                category=category or _BY_LEVEL.get(level),
                roles=frozenset(),
                individual_elements=elements,
                weekly_rest_day=rest,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _paid(
    level: str,
    kind: OvertimeKind,
    *shifts: ShiftWorkEvent,
    turnista: bool | None = None,
    category: WorkerCategory | None = None,
) -> Decimal:
    result = _run(
        level,
        OvertimeEvent(
            date(2026, 3, 10), Decimal(2), kind=kind, in_periodic_shift=turnista
        ),
        *shifts,
        category=category,
    )
    (amount,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))
    return amount


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "25.50"),
        (OvertimeKind.HOLIDAY, "27.31"),
        (OvertimeKind.NIGHT, "28.22"),
    ],
    ids=["day", "holiday", "night"],
)
def test_the_operai_column(kind: OvertimeKind, amount: str) -> None:
    """Level 4: the hour of 9.1235 and 40%, 50% and 55% of 9.0640, twice."""
    assert _paid("4", kind) == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "30.80"),
        (OvertimeKind.HOLIDAY, "36.28"),
        (OvertimeKind.NIGHT, "36.28"),
    ],
    ids=["day", "holiday", "night"],
)
def test_the_impiegati_column(kind: OvertimeKind, amount: str) -> None:
    """Level 2: the hour of 11.0181 and 40%, 65% and 65% of 10.9586, twice."""
    assert _paid("2", kind) == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "25.50"),
        (OvertimeKind.HOLIDAY, "30.03"),
        (OvertimeKind.NIGHT, "30.03"),
    ],
    ids=["day", "holiday", "night"],
)
def test_the_impiegato_of_an_operai_level(kind: OvertimeKind, amount: str) -> None:
    """Level 4, impiegato: 9.1235 and 40%, 65% and 65% of 9.0640, twice."""
    paid = _paid("4", kind, category=WorkerCategory.IMPIEGATO)

    assert paid == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "amount"), [("4", "27.31"), ("2", "32.99")], ids=["operaio", "impiegato"]
)
def test_the_turnista_after_the_night_shift(level: str, amount: str) -> None:
    """Row 9: 50% for both columns, after the shift of 9 March from 22."""
    night = ShiftWorkEvent(date(2026, 3, 9), hours=Decimal(8), kind=ShiftKind.NIGHT)

    assert _paid(level, OvertimeKind.NIGHT, night, turnista=True) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "amount"), [("4", "28.22"), ("2", "36.28")], ids=["operaio", "impiegato"]
)
def test_the_turnista_without_a_night_shift(level: str, amount: str) -> None:
    """Row 6: two hours after an afternoon shift 14-22 take 55% and 65%."""
    day = ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=ShiftKind.DAY)

    assert _paid(level, OvertimeKind.NIGHT, day, turnista=True) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "amount"),
    [("4", "139.27"), ("2", "186.89")],
    ids=["operaio", "impiegato"],
)
def test_ten_hours_of_overtime_on_the_rest_day(level: str, amount: str) -> None:
    """Eight hours at row 2 and two at row 3, with no input of the day."""
    result = _run(
        level, OvertimeEvent(_SUNDAY, Decimal(10), kind=OvertimeKind.REST_DAY)
    )

    assert _of_event(result, 0) == Decimal(amount)
    assert "overtime_tier_not_applied" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("level", "amount"), [("4", "30.03"), ("2", "41.76")], ids=["operaio", "impiegato"]
)
def test_the_overtime_after_eight_hours_of_holiday_work(
    level: str, amount: str
) -> None:
    """The eight hours of lavoro festivo place the two of overtime at row 3."""
    result = _run(
        level,
        HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.REST_DAY),
        OvertimeEvent(_SUNDAY, Decimal(2), kind=OvertimeKind.REST_DAY),
    )

    assert _of_event(result, 1) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "category", "day", "night"),
    [
        ("4", WorkerCategory.OPERAIO, "127.49", "141.09"),
        ("4", WorkerCategory.IMPIEGATO, "127.49", "150.15"),
        ("2", WorkerCategory.IMPIEGATO, "154.02", "181.41"),
    ],
    ids=["operaio", "impiegato", "impiegato-of-2"],
)
def test_the_overtime_of_a_sunday_with_the_rest_on_another_day(
    level: str, category: WorkerCategory, day: str, night: str
) -> None:
    """C. X: not lavoro festivo.  Ten hours at row 1, or at row 6 by night."""
    for kind, amount in (
        (OvertimeKind.SUNDAY, day),
        (OvertimeKind.NIGHT_SUNDAY, night),
    ):
        result = _run(
            level,
            OvertimeEvent(_SUNDAY, Decimal(10), kind=kind),
            category=category,
            rest=Weekday.MONDAY,
        )

        assert _of_event(result, 0) == Decimal(amount)
        assert "overtime_tier_not_applied" not in {i.code for i in result.issues}


def test_the_night_overtime_of_a_turnista_on_an_ordinary_sunday() -> None:
    """Row 9 after the shift of Saturday from 22: 18.247 + 9.0640 = 27.31."""
    night = ShiftWorkEvent(date(2026, 3, 14), hours=Decimal(8), kind=ShiftKind.NIGHT)
    event = OvertimeEvent(
        _SUNDAY, Decimal(2), kind=OvertimeKind.NIGHT_SUNDAY, in_periodic_shift=True
    )

    assert _of_event(_run("4", event, night, rest=Weekday.MONDAY), 0) == Decimal(
        "27.31"
    )


def test_the_ordinary_night_hours_of_that_sunday_keep_both_premiums() -> None:
    """Our reading of cc. X and XIII, level 4, operaio, eight hours.

    45% of 9.0640 is 32.63, and 10% of paga base and contingenza is 7.25: the
    text does not say whether the first absorbs the second.
    """
    result = _run(
        "4",
        NightShiftEvent(_SUNDAY, hours=Decimal(8)),
        HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY),
        rest=Weekday.MONDAY,
    )

    assert _of_event(result, 0) == Decimal("32.63")
    assert _of_event(result, 1) == Decimal("7.25")


@pytest.mark.parametrize(("level", "amount"), [("5", "6.71"), ("3", "7.72")])
def test_the_ordinary_sunday_leaves_the_superminimo_out(
    level: str, amount: str
) -> None:
    """Eight hours at 10%, the same with a superminimo of 100 and without it."""
    sunday = HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY)
    superminimo = IndividualElement("superminimo", Decimal(100))
    for elements in ((), (superminimo,)):
        result = _run(
            level, sunday, category=WorkerCategory.IMPIEGATO, elements=elements
        )
        assert _of_event(result, 0) == Decimal(amount)


def _of_event(result: PeriodResult, index: int) -> Decimal:
    (amount,) = (
        i.amount for i in result.pay_items if i.item_id.endswith(f"_evt{index}")
    )
    return amount


@pytest.mark.parametrize(
    ("day", "before"),
    [(date(2026, 3, 15), None), (date(2026, 3, 10), Decimal(0))],
    ids=["rest day", "holiday"],
)
@pytest.mark.parametrize(
    ("category", "four", "ten"),
    [
        (WorkerCategory.OPERAIO, "56.43", "149.24"),
        (WorkerCategory.IMPIEGATO, "60.06", "156.50"),
    ],
    ids=["operaio", "impiegato"],
)
def test_the_night_overtime_of_a_holiday(
    day: date,
    before: Decimal | None,
    category: WorkerCategory,
    four: str,
    ten: str,
) -> None:
    """Row 7 is "oltre le 8 ore": before them the night overtime of row 6.

    Level 4, the hour of 9.1235 and the quota of 9.0640: four hours at 55% or
    65%; ten hours, eight at that rate and two at 100%.  The rest day has no
    ordinary hours before; those of a holiday are stated.
    """
    for hours, amount in ((4, four), (10, ten)):
        event = OvertimeEvent(
            day,
            Decimal(hours),
            kind=OvertimeKind.NIGHT_HOLIDAY,
            daily_hours_before=before,
        )

        result = _run("4", event, category=category)

        assert _of_event(result, 0) == Decimal(amount)


def test_the_night_overtime_after_eight_hours_of_a_holiday() -> None:
    """Level 4, operaio: two hours after the eight worked, 100% of 9.0640."""
    event = OvertimeEvent(
        date(2026, 3, 10),
        Decimal(2),
        kind=OvertimeKind.NIGHT_HOLIDAY,
        daily_hours_before=Decimal(8),
    )

    assert _of_event(_run("4", event), 0) == Decimal("36.38")
