"""Acconciatura: the pay of a month, the increments, the thirteenth, the Sundays.

- Renewal of 20 May 2024 (PDF pp. 17 and 20-21), minimi from January and from October
  2026: 1,699.67 and 1,722.76; 1,552.68 and 1,573.78; 1,472.00 and 1,492.00; 1,387.87
  and 1,406.73.
- CCNL of 3 October 2011, art. 36 (p. 42): "per ogni biennio e fino ad un massimo di 5
  bienni", 9.30, 8.26, 7.75 and 7.23, "dal primo giorno del mese immediatamente
  successivo"; on a change of level, "rivalutazione degli scatti maturati".
- Art. 20 (p. 26): the pay of a part time by the hours of the week.
- Art. 40, renewal of 8 September 2014 (p. 15): the thirteenth is "una mensilità di
  retribuzione globale", "La frazione di mese superiore a 15 giorni si considera come
  mese intero"; the maternity counts "ad integrazione delle quote erogate dagli
  Istituti preposti": INPS pays 80% of those months, the firm 20%.
- Art. 28 point 4 (p. 37): 4 November and a holiday of the list on a Sunday, "un
  importo pari a 1/26 della retribuzione mensile".

By hand, level 3 with three increments: 1,495.25, from October 1,515.25.  November 2026
has All Saints on a Sunday and 4 November: 2 x 1,515.25 / 26 = 2 x 58.28.  Five months
of compulsory leave take 1,515.25 x 5 / 12 x 80% = 505.08 off the thirteenth.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    Employment,
    PayrollRun,
    PeriodFacts,
)
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"
_HIRED = date(2020, 1, 1)


def _gross(month: int = 3, run: PayrollRun | None = None, **worker: Any) -> Decimal:  # noqa: ANN401
    fields: dict[str, Any] = {
        "level_code": "3",
        "category": WorkerCategory.OPERAIO,
    } | worker
    return commercio_run(month=month, run=run, ccnl_id=_ID, **fields).period_gross


@pytest.mark.parametrize(
    ("level", "march", "october"),
    [
        ("1", "1699.67", "1722.76"),
        ("2", "1552.68", "1573.78"),
        ("3", "1472.00", "1492.00"),
        ("4", "1387.87", "1406.73"),
    ],
    ids=["one", "two", "three", "four"],
)
def test_the_minimo_of_a_new_hire(level: str, march: str, october: str) -> None:
    """The two tables of 2026."""
    new: dict[str, Any] = {
        "level_code": level,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
    }

    assert [_gross(3, **new), _gross(10, **new)] == [Decimal(march), Decimal(october)]


@pytest.mark.parametrize(
    ("level", "hired", "pay"),
    [
        ("1", date(2024, 3, 1), "1708.97"),
        ("2", date(2024, 3, 1), "1560.94"),
        ("3", date(2024, 3, 1), "1479.75"),
        ("4", date(2024, 3, 1), "1395.10"),
        ("3", date(2024, 4, 1), "1472.00"),
        ("3", date(2016, 3, 1), "1510.75"),
        ("3", date(2013, 9, 1), "1510.75"),
    ],
    ids=["one", "two", "three", "four", "23-months", "120-months", "150-months"],
)
def test_the_increments_of_the_seniority(level: str, hired: date, pay: str) -> None:
    """One each 24 months, from the month after, five at most."""
    period = EmploymentPeriod(hired)

    assert _gross(3, level_code=level, employment_period=period) == Decimal(pay)


def test_a_change_of_level_reprices_the_increments() -> None:
    """Three increments of level 3 become 3 x 8.26 at level 2 at once."""
    seniority = replace(
        SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        promotion=SeniorityPromotion(date(2026, 2, 1), "3"),
    )

    assert _gross(3, level_code="2", seniority=seniority) == Decimal("1577.46")


def test_the_pay_of_a_half_time() -> None:
    """1,495.25 / 2."""
    half: dict[str, Any] = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }

    assert _gross(3, **half) == Decimal("747.63")


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (_HIRED, "1515.25"),
        (date(2026, 6, 15), "870.33"),
        (date(2026, 6, 16), "746.00"),
    ],
    ids=["whole-year", "sixteen-days-of-june", "fifteen-days-of-june"],
)
def test_the_thirteenth(hired: date, paid: str) -> None:
    """1,492.00 x 7 / 12 with June, 6 / 12 without."""
    run = PayrollRun.thirteenth(2026, 12)

    assert _gross(12, run, employment_period=EmploymentPeriod(hired)) == Decimal(paid)


def test_the_two_holidays_of_november() -> None:
    """1,515.25 and twice 58.28; October has no such day."""
    assert _gross(11) == Decimal("1631.81")
    assert _gross(10) == Decimal("1515.25")


def _thirteenth(*events: WorkEvent) -> Decimal:
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=_ID,
                level_code="3",
                category=WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                contract_type=Permanent(),
                tfr_treasury_fund=False,
                employment_period=EmploymentPeriod(_HIRED),
                roles=frozenset(),
            ),
            employer=EMPLOYER,
            current_year=employment_only(),
            periods={m: PeriodFacts(events=events) for m in range(3, 8)},
        )
    )
    (paid,) = [
        r.period_gross
        for r in year.period_results
        if r.run is not None and str(r.run.run_id) == "2026-12-thirteenth"
    ]
    return paid


def test_the_thirteenth_after_a_maternity() -> None:
    """March to July at 20%: 1,515.25 x 8 / 12 = 1,010.17, 505.08 less."""
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31))

    assert _thirteenth() == Decimal("1515.25")
    assert _thirteenth(leave) == Decimal("1010.17")
