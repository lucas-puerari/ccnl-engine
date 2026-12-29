"""The pay in figures of Federmeccanica: minimi, scatti, standby, travel.

CCNL 22 November 2025, definitive text: minimi of p. 149, scatti of p. 134,
standby of p. 118 (from 1 June 2026), travel allowance of p. 56 (from 1 June
2026), welfare of pp. 142-143, metaSalute of p. 141.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    StandbyEvent,
    StandbyKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_DAY = date(2026, 9, 8)
_CATEGORY = {
    "D1": WorkerCategory.OPERAIO,
    "D2": WorkerCategory.OPERAIO,
    "C1": WorkerCategory.OPERAIO,
    "C2": WorkerCategory.OPERAIO,
    "C3": WorkerCategory.OPERAIO,
    "B1": WorkerCategory.IMPIEGATO,
    "B2": WorkerCategory.IMPIEGATO,
    "B3": WorkerCategory.IMPIEGATO,
    "A1": WorkerCategory.QUADRO,
}


@pytest.mark.parametrize(
    ("level", "from_2026", "from_2027", "scatto"),
    [
        pytest.param("D1", "1784.94", "1833.02", "21.59", id="D1"),
        pytest.param("D2", "1979.37", "2032.70", "25.05", id="D2"),
        pytest.param("C1", "2022.12", "2076.59", "25.05", id="C1"),
        pytest.param("C2", "2064.88", "2120.52", "26.75", id="C2"),
        pytest.param("C3", "2211.43", "2271.01", "29.64", id="C3"),
        pytest.param("B1", "2370.33", "2434.19", "32.43", id="B1"),
        pytest.param("B2", "2542.98", "2611.49", "36.41", id="B2"),
        pytest.param("B3", "2838.99", "2915.48", "40.96", id="B3"),
        pytest.param("A1", "2907.01", "2985.33", "40.96", id="A1"),
    ],
)
def test_the_minimo_and_the_five_scatti(
    level: str, from_2026: str, from_2027: str, scatto: str
) -> None:
    """16 and 17 years of service: five scatti, the most the clause counts."""
    for year, minimo in ((2026, from_2026), (2027, from_2027)):
        result = run(
            6,
            level=level,
            category=_CATEGORY[level],
            year=year,
            hired=date(2010, 1, 1),
        )
        assert paid(result, f"base_salary_{year}-06-regular") == Decimal(minimo)
        assert paid(result, f"seniority_{year}-06-regular") == Decimal(scatto) * 5


@pytest.mark.parametrize(
    ("month", "scatti"),
    [pytest.param(6, 0, id="biennio-month"), pytest.param(7, 1, id="month-after")],
)
def test_the_scatto_runs_from_the_month_after(month: int, scatti: int) -> None:
    """Hired on 10 June 2024: the biennio ends in June 2026, paid from July."""
    result = run(month, hired=date(2024, 6, 10))
    assert paid(result, f"seniority_2026-0{month}-regular") == Decimal("29.64") * scatti


@pytest.mark.parametrize(
    ("level", "kind", "quantity", "amount"),
    [
        pytest.param("D1", "HOURS", 8, "2.94", id="D1-8-hours"),
        pytest.param("D1", "WORKED_DAY", 1, "5.87", id="D1-worked-day"),
        pytest.param("D1", "REST_DAY", 1, "8.83", id="D1-free-day"),
        pytest.param("D1", "HOLIDAY", 1, "9.55", id="D1-holiday"),
        pytest.param("D1", "WEEK", 1, "38.18", id="D1-week"),
        pytest.param("D1", "WEEK_HOLIDAY", 1, "38.90", id="D1-week-holiday"),
        pytest.param("D1", "WEEK_HOLIDAY_REST_DAY", 1, "41.86", id="D1-week-both"),
        pytest.param("C3", "WORKED_DAY", 1, "7.00", id="C3-worked-day"),
        pytest.param("C3", "REST_DAY", 1, "10.98", id="C3-free-day"),
        pytest.param("C3", "HOLIDAY", 1, "11.78", id="C3-holiday"),
        pytest.param("C3", "WEEK", 1, "45.98", id="C3-week"),
        pytest.param("C3", "WEEK_HOLIDAY", 1, "46.78", id="C3-week-holiday"),
        pytest.param("C3", "WEEK_HOLIDAY_REST_DAY", 1, "50.76", id="C3-week-both"),
        pytest.param("B1", "WORKED_DAY", 1, "8.03", id="B1-worked-day"),
        pytest.param("B1", "REST_DAY", 1, "13.23", id="B1-free-day"),
        pytest.param("B1", "HOLIDAY", 1, "13.92", id="B1-holiday"),
        pytest.param("B1", "WEEK", 1, "53.38", id="B1-week"),
        pytest.param("B1", "WEEK_HOLIDAY", 1, "54.07", id="B1-week-holiday"),
        pytest.param("B1", "WEEK_HOLIDAY_REST_DAY", 1, "59.27", id="B1-week-both"),
    ],
)
def test_the_standby_table(level: str, kind: str, quantity: int, amount: str) -> None:
    """The three bands of p. 118; an hour is a sixteenth of the worked day."""
    event = StandbyEvent(_DAY, StandbyKind[kind], Decimal(quantity))
    result = run(9, event, level=level, category=_CATEGORY[level])
    assert paid(result, "_evt0") == Decimal(amount)


def test_a_call_with_an_intervention_adds_five_euros() -> None:
    """P. 119: 45.98 of the week and two calls, 55.98."""
    event = StandbyEvent(_DAY, StandbyKind.WEEK, Decimal(1), 2)
    assert paid(run(9, event), "_evt0") == Decimal("55.98")


@pytest.mark.parametrize(
    ("meals", "overnight", "amount"),
    [
        pytest.param(1, False, "13.13", id="one-meal"),
        pytest.param(2, False, "26.26", id="two-meals"),
        pytest.param(0, True, "25.03", id="night"),
        pytest.param(2, True, "51.29", id="whole"),
    ],
)
def test_the_travel_allowance(meals: int, overnight: bool, amount: str) -> None:
    """The quotas of p. 56 for a day outside the comune."""
    event = TravelAllowanceEvent(
        _DAY,
        1,
        outside_municipality=True,
        meals_lodging="none",
        meals=meals,
        overnight=overnight,
    )
    assert paid(run(9, event), "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("year", "month", "week", "amount"),
    [
        pytest.param(2026, 2, None, "250", id="february-2026"),
        pytest.param(2026, 2, (20, 40), "250", id="part-time-is-not-cut"),
        pytest.param(2026, 6, None, "0", id="not-again-in-june-2026"),
        pytest.param(2027, 6, None, "250", id="june-2027"),
    ],
)
def test_the_welfare_of_the_year(
    year: int, month: int, week: tuple[int, int] | None, amount: str
) -> None:
    """250 a year, in February for 2026 alone, whole for a part time."""
    result = run(month, year=year, week=week)
    assert paid(result, "_welfare") == Decimal(amount)


def test_metasalute_is_thirteen_euros_a_month() -> None:
    """P. 141: 156 a year, 13 a month, paid by the employer alone."""
    result = run(9)
    assert paid(result, "metasalute_2026-09-regular_er") == Decimal("13.00")
