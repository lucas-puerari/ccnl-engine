"""Autoferrotranvieri: acting pay, the quadri, the Sunday holiday and Priamo.

Intesa of 11 December 2024, p. 2: neither the EDR 2024 nor the trattamento
integrativo is part of the retribuzione normale, so the gap of a reggenza
(R.D. 148/1931, Annex A, art. 18) is of the pay without them.  Accordo of 27
November 2000: art. 3 lett. f gives the indennita di funzione to "i Quadri",
and art. 2 lett. A point 8 (p. 70 of the compilation) says the quadri "sono
individuati dall'azienda".  Art. 15 of 1976: the day is the month over 30.
Verbale of 5 April 2017, points 1 and 3, p. 1: 6.80 euro a month to Priamo,
"riproporzionato" for part time.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    HigherDuties,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.autoferro_cases import paid, run

pytestmark = pytest.mark.census("autoferrotranvieri-internavigatori")


@pytest.mark.parametrize(
    ("replaces_absent", "amounts"),
    [(False, ["223.54"]), (True, [])],
    ids=["reggenza", "sickness-cover"],
)
def test_a_month_of_acting_pay(replaces_absent: bool, amounts: list[str]) -> None:
    """From parametro 140 to 175, three scatti of 21.46 on the lower one.

    1,965.57 - (1,677.65 + 64.38) = 223.54; the cover of a colleague who is
    sick "non è considerata reggenza".
    """
    result = run(
        level="140",
        higher_duties=(
            HigherDuties(
                "175",
                date(2026, 9, 1),
                date(2026, 9, 30),
                replaces_absent=replaces_absent,
            ),
        ),
    )

    assert paid(result, "HIGHER_DUTIES") == [Decimal(a) for a in amounts]


@pytest.mark.parametrize(
    ("level", "base", "allowance"),
    [("250", "2584.79", "72.30"), ("230", "2419.32", "51.65")],
)
def test_the_function_allowance_is_of_the_quadri(
    level: str, base: str, allowance: str
) -> None:
    """2,657.09 and 2,470.97 in the table, less 72.30 and 51.65."""
    clerk = run(level=level, category=WorkerCategory.IMPIEGATO)
    quadro = run(level=level, category=WorkerCategory.QUADRO)

    assert paid(clerk, "base_salary") == paid(quadro, "base_salary") == [Decimal(base)]
    assert paid(clerk, "INDENNITA_FUNZIONE") == []
    assert paid(quadro, "INDENNITA_FUNZIONE") == [Decimal(allowance)]


def test_a_holiday_on_sunday_is_a_thirtieth_of_the_month() -> None:
    """25 April 2027: (1,965.57 + 80.55) / 30 = 68.20; over 26 it was 78.70."""
    result = run(run=PayrollRun.regular(2027, 4), payment_date=date(2027, 4, 27))

    assert paid(result, "sunday_holiday") == [Decimal("68.20")]


def test_the_contractual_priamo_quota_of_a_part_time_worker() -> None:
    """Half the time has half of 6.80 and of its 10% of solidarity, 0.68."""
    whole = run()
    half = run(
        weekly_hours=WeeklyHours(Decimal("19.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )

    for result, quota, solidarity in ((whole, "6.80", "0.68"), (half, "3.40", "0.34")):
        assert paid(result, "pension_fund_employer") == [Decimal(quota)]
        assert paid(result, "pension_solidarity") == [Decimal(solidarity)]


@pytest.mark.parametrize(
    ("counted_from", "scatti"),
    [(date(2020, 1, 1), "64.38"), (date(2022, 1, 1), "42.92")],
    ids=["from-the-hire", "without-24-months"],
)
def test_the_whole_apprenticeship_counts_for_who_is_kept_on(
    counted_from: date, scatti: str
) -> None:
    """Hired as an apprentice in January 2020 and kept on: three scatti.

    Art. 22 c. 10 of 2015 (p. 39): "l'intero periodo di apprendistato
    professionalizzante è utile ai fini della maturazione dell'anzianità di
    servizio".  By March 2026 it is 74 months, 3 x 21.46 at parametro 140;
    without the first 24 months, the older rule, it would be 50 and two.
    """
    result = run(
        level="140",
        month=3,
        seniority=SeniorityFact.since(counted_from, SenioritySource.EMPLOYER_RECORDS),
    )

    assert paid(result, "seniority") == [Decimal(scatti)]


@pytest.mark.parametrize(
    ("hours", "night", "amount"),
    [(None, False, "28.27"), (None, True, "50.88"), ("19.5", False, "28.27")],
    ids=["day", "night", "half-time"],
)
def test_the_diaria_of_the_pay_before_2015(
    hours: str | None, *, night: bool, amount: str
) -> None:
    """Parametro 175, August 2026: 350 euro of rises since the freeze.

    2,046.12 - 350.00 = 1,696.12; / 30 x 50% = 28.27 and x 90% = 50.88.
    Part-time clause f (2013 compilation, p. 109): "nella stessa misura dei
    lavoratori a tempo pieno", so half time also gets 28.27.
    """
    week = None if hours is None else WeeklyHours(Decimal(hours))
    trip = TravelAllowanceEvent(
        date(2026, 9, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(13),
        overnight=night,
    )
    full = None if week is None else WeeklyHours(Decimal(39))
    result = run(trip, weekly_hours=week, full_time_weekly_hours=full)

    assert paid(result, "_evt0") == [Decimal(amount)]
