"""Aziende termali art. 24 (CCNL of 8 October 2024, PDF p. 40): overtime.

The table of maggiorazioni, column "Operai e Int." and "Impiegati": 1) diurno
40% and 40%; 4) nelle festività 50% and 65%; 6) notturno 55% and 65%; 9)
"Lavoro straordinario dei turnisti in aggiunta al lavoro notturno di 8 ore
iniziato alle 22" 50% and 50%, on the shift of 8 hours the run states; any
other night overtime of a turnista is row 6.  The hourly quota is the monthly pay over
173.33 (art. 24 c. XII): March 2026, level 4 (operaio) 1,581.38 / 173.33 =
9.1235, level 2 (impiegato) 1,909.77 / 173.33 = 11.0181.  Two hours.

Rows 2 "Lavoro festivo (domenica o giorno di riposo compensativo)" 50% and
65% and 3 "Lavoro straordinario festivo oltre le 8 ore" 65% and 90%, on
Sunday 15 March, ten hours in all:

- ten of overtime: operaio 9.1235 x (8 x 1.50 + 2 x 1.65) = 139.59, impiegato
  11.0181 x (8 x 1.65 + 2 x 1.90) = 187.31;
- eight of holiday work and two of overtime: 9.1235 x 2 x 1.65 = 30.11,
  11.0181 x 2 x 1.90 = 41.87.

Art. 15, nota a verbale (PDF pp. 31-32): levels 3, 4 and 5 hold impiegati and
operai.  The impiegato of level 4 has the column of the impiegati on the same
quota: day 9.1235 x 2 x 1.40 = 25.55, holiday and night x 1.65 = 30.11.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.errors import MissingRuleError
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from ccnl_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)

if TYPE_CHECKING:
    from ccnl_engine.event.types import WorkEvent
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("aziende-termali-federterme")

_HIRED = date(2025, 1, 1)
_SUNDAY = date(2026, 3, 15)
#: The category of the worker of the runs of each level.
_BY_LEVEL = {"4": WorkerCategory.OPERAIO, "2": WorkerCategory.IMPIEGATO}


def _run(
    level: str, *events: WorkEvent, category: WorkerCategory | None = None
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code=level,
                category=category or _BY_LEVEL.get(level),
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
        (OvertimeKind.WEEKDAY, "25.55"),
        (OvertimeKind.HOLIDAY, "27.37"),
        (OvertimeKind.NIGHT, "28.28"),
    ],
    ids=["day", "holiday", "night"],
)
def test_the_operai_column(kind: OvertimeKind, amount: str) -> None:
    """Level 4: 140%, 150% and 155% of 9.1235 for two hours."""
    assert _paid("4", kind) == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "30.85"),
        (OvertimeKind.HOLIDAY, "36.36"),
        (OvertimeKind.NIGHT, "36.36"),
    ],
    ids=["day", "holiday", "night"],
)
def test_the_impiegati_column(kind: OvertimeKind, amount: str) -> None:
    """Level 2: 140%, 165% and 165% of 11.0181 for two hours."""
    assert _paid("2", kind) == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "25.55"),
        (OvertimeKind.HOLIDAY, "30.11"),
        (OvertimeKind.NIGHT, "30.11"),
    ],
    ids=["day", "holiday", "night"],
)
def test_the_impiegato_of_an_operai_level(kind: OvertimeKind, amount: str) -> None:
    """Level 4, impiegato: 140%, 165% and 165% of 9.1235 for two hours."""
    paid = _paid("4", kind, category=WorkerCategory.IMPIEGATO)

    assert paid == Decimal(amount)


@pytest.mark.parametrize("level", ["3", "5"])
def test_the_premium_is_not_guessed_without_the_category(level: str) -> None:
    """The two columns differ at night: the run stops and asks for the rate."""
    with pytest.raises(MissingRuleError, match="no overtime value"):
        _paid(level, OvertimeKind.NIGHT)


@pytest.mark.parametrize(
    ("level", "amount"), [("4", "27.37"), ("2", "33.05")], ids=["operaio", "impiegato"]
)
def test_the_turnista_after_the_night_shift(level: str, amount: str) -> None:
    """Row 9: 50% for both columns, after the shift of 9 March from 22."""
    night = ShiftWorkEvent(date(2026, 3, 9), hours=Decimal(8), kind=ShiftKind.NIGHT)

    assert _paid(level, OvertimeKind.NIGHT, night, turnista=True) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "amount"), [("4", "28.28"), ("2", "36.36")], ids=["operaio", "impiegato"]
)
def test_the_turnista_without_a_night_shift(level: str, amount: str) -> None:
    """Row 6: two hours after an afternoon shift 14-22 are 155% and 165%."""
    day = ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=ShiftKind.DAY)

    assert _paid(level, OvertimeKind.NIGHT, day, turnista=True) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "amount"),
    [("4", "139.59"), ("2", "187.31")],
    ids=["operaio", "impiegato"],
)
def test_ten_hours_of_overtime_on_the_rest_day(level: str, amount: str) -> None:
    """Eight hours at row 2 and two at row 3, with no input of the day."""
    result = _run(level, OvertimeEvent(_SUNDAY, Decimal(10), kind=OvertimeKind.SUNDAY))

    assert _of_event(result, 0) == Decimal(amount)
    assert "overtime_tier_not_applied" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("level", "amount"), [("4", "30.11"), ("2", "41.87")], ids=["operaio", "impiegato"]
)
def test_the_overtime_after_eight_hours_of_holiday_work(
    level: str, amount: str
) -> None:
    """The eight hours of lavoro festivo place the two of overtime at row 3."""
    result = _run(
        level,
        HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.REST_DAY),
        OvertimeEvent(_SUNDAY, Decimal(2), kind=OvertimeKind.SUNDAY),
    )

    assert _of_event(result, 1) == Decimal(amount)


def _of_event(result: PeriodResult, index: int) -> Decimal:
    (amount,) = (
        i.amount for i in result.pay_items if i.item_id.endswith(f"_evt{index}")
    )
    return amount
