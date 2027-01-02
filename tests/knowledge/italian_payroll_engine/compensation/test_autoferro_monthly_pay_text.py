"""Autoferrotranvieri: the normal pay, its parts, the scatti and the 13th month.

Accordo of 27 November 2000, art. 3 and Tabella allegato 1 (CNEL deposit 728, a
typed transcription without pages): tabellare, ex contingenza, scatti, TDR and
the 32,000 lire of indennita di mensa are the retribuzione normale.  Rises at
parametro 175, in proportion for the others: 538 euro from 2001 to 2023 and,
by the intesa of 11 December 2024 (p. 2), 60 from March 2025 and 100 from August
2026.  Accordo of 28 November 2015, art. 20 (part time, p. 34).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, LeaveTakenEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.autoferro_cases import paid, run

pytestmark = pytest.mark.census("autoferrotranvieri-internavigatori")

_CENT = Decimal("0.01")

#: Parametro: tabellare, ex contingenza and TDR of 2000, the lire in euro.
_TABLE = (
    "250:942.53:554.80:73.78 230:867.13:550.41:67.88 210:791.73:546.39:61.97 "
    "193:727.64:542.39:56.96 190:716.33:542.39:56.07 188:708.79:540.51:55.48 "
    "183:689.93:540.51:54.01 180:678.62:539.62:53.12 178:671.08:539.62:52.53 "
    "175:659.77:539.62:51.65 170:640.92:539.62:50.17 165:622.07:536.60:48.69 "
    "160:603.22:536.60:47.22 158:595.68:536.60:46.63 155:584.37:533.58:45.74 "
    "154:580.60:533.58:45.45 153:576.83:533.58:45.15 151:569.29:533.58:44.56 "
    "143:539.13:533.58:42.20 140:527.82:533.58:41.32 139:524.05:533.58:41.02 "
    "138:520.28:533.58:40.73 135:508.97:530.19:39.84 130:490.12:530.19:38.37 "
    "129:486.35:530.19:38.07 123:463.73:530.19:36.30 121:456.19:527.56:35.71 "
    "116:437.34:527.56:34.23 110:414.71:527.56:32.46 100:377.01:524.20:29.51"
)
_ROWS = [tuple(row.split(":")) for row in _TABLE.split()]


@pytest.mark.parametrize(
    ("level", "tabellare", "contingenza", "tdr"), _ROWS, ids=[r[0] for r in _ROWS]
)
@pytest.mark.parametrize(
    ("month", "rises"), [(7, 598), (8, 698)], ids=["march-2025", "august-2026"]
)
def test_the_parts_of_the_monthly_pay(
    month: int, rises: int, level: str, tabellare: str, contingenza: str, tdr: str
) -> None:
    """Parametro 175: 659.77 + 538 + 60 + 539.62 + 51.65 + 16.53 = 1,865.57.

    From August 1,965.57.  The tables round each rise to the cent, so a
    parametro may differ by three cents from the sum.
    """
    category = WorkerCategory.IMPIEGATO if level == "155" else WorkerCategory.OPERAIO
    whole = (
        Decimal(tabellare)
        + Decimal(rises) * Decimal(level) / 175
        + Decimal(contingenza)
        + Decimal(tdr)
        + Decimal("16.53")
    )

    (base,) = paid(run(level=level, category=category, month=month), "base_salary")

    assert abs(base - whole) <= 3 * _CENT


@pytest.mark.parametrize(
    ("hired", "scatti"),
    [
        (date(2024, 10, 1), []),
        (date(2024, 9, 1), ["26.85"]),
        (date(2014, 9, 1), ["161.10"]),
        (date(2004, 9, 1), ["161.10"]),
    ],
    ids=["23-months", "2-years", "12-years", "22-years"],
)
def test_six_scatti_one_every_two_years(hired: date, scatti: list[str]) -> None:
    """Accordo of 25 July 1997, art. 3: 26.85 each at parametro 175, at most six."""
    result = run(period=EmploymentPeriod(hired))

    assert [a for a in paid(result, "seniority") if a] == [Decimal(a) for a in scatti]


def test_half_time_has_half_the_pay() -> None:
    """Art. 20 c. 3 (p. 34): 19.5 hours of 39: 1,965.57 / 2 = 982.79."""
    result = run(
        weekly_hours=WeeklyHours(Decimal("19.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )

    assert paid(result, "base_salary") == [Decimal("982.79")]


@pytest.mark.parametrize(
    ("hired", "amount"),
    [(date(2020, 1, 1), "1564.59"), (date(2026, 1, 20), "1337.05")],
    ids=["nine-months", "from-20-january"],
)
def test_the_thirteenth_goes_by_twelfths(hired: date, amount: str) -> None:
    """Art. 18 of 1976: a month of more than 15 days is a whole twelfth.

    To 30 September (1,965.57 + 80.55 + 40.00) x 9 / 12 = 1,564.59; hired on 20
    January, 12 days of it, (1,965.57 + 40.00) x 8 / 12 = 1,337.05.
    """
    period = EmploymentPeriod(hired, date(2026, 9, 30), TerminationCause.RESIGNATION)

    assert paid(run(period=period), "extra_month_thirteenth") == [Decimal(amount)]


def test_an_unauthorised_day_is_not_paid() -> None:
    """Arts. 15 and 63 of 1976: a thirtieth of 2,046.12, 68.20."""
    event = AbsenceEvent(date(2026, 9, 3), hours=Decimal("6.5"), working_days=1)

    assert paid(run(event), "_evt0") == [Decimal("68.20")]


def test_an_apprentice_has_the_whole_pay_of_the_parametro() -> None:
    """Art. 22 cc. 8 and 15 (pp. 38-39): the access parametro, training included."""
    apprentice = run(level="140", contract_type=Apprentice(months_elapsed=10))

    assert paid(apprentice, "base_salary") == [Decimal("1677.65")]


def test_a_day_of_an_abolished_holiday_is_paid() -> None:
    """Art. 29 c. 1 (p. 48): four days a year "di ferie o permesso retribuito"."""
    day = LeaveTakenEvent(date(2026, 9, 10), LeaveBucket.EX_FESTIVITA, Decimal("6.5"))

    assert run(day).paid_gross == run().paid_gross
