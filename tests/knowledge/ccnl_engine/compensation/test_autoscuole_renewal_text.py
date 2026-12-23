"""Autoscuole, the renewal of 18 November 2026 (pp. 8-9, page images).

Art. 52, "Nuovo minimo tabellare dal 1/11/2026": Quadri 2.247,75, 5°
1.845,82, 4° 1.649,81, 3° 1.566,83, 2° 1.511,98, 1° 1.340,20, each the total
with the contingenza and the EDR; the quadro adds 25,82 of indennità di
funzione (art. 6).

Una tantum: "900,00 euro al quarto livello da erogare con le mensilità di
gennaio 2027 con importo di euro 500,00 e i restanti 400,00 euro con la
mensilità di marzo 2027"; the other levels by the table of p. 9, in the same
shares: level 3 833,33 x 5/9 = 462,96 and 370,37.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.una_tantum.rules import una_tantum_events
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from ccnl_engine.run.models import RunKind
from ccnl_engine.run.types import PeriodId

if TYPE_CHECKING:
    from ccnl_engine.period.requests import PeriodCalculationRequest

_ID = "autoscuole-unasca"
_HIRED = date(2025, 11, 3)
_ALWAYS = date(2020, 1, 1)
_FUNDS = frozenset({"fondo_est", "ente_bilaterale"})


def _monthly_pay(level: str, month: int) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10), contractual_funds=_FUNDS),
        )
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith(("base_salary", "allowance"))
        ),
        Decimal(0),
    )


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "october", "november"),
    [
        ("Q", "2066.16", "2273.57"),
        ("5", "1684.04", "1845.82"),
        ("4", "1509.81", "1649.81"),
        ("3", "1437.20", "1566.83"),
        ("2", "1388.57", "1511.98"),
        ("1", "1236.50", "1340.20"),
    ],
)
def test_the_totals_of_art_52(level: str, october: str, november: str) -> None:
    """The month before pays the table of 2022, November the new one."""
    paid = (_monthly_pay(level, 10), _monthly_pay(level, 11))

    assert paid == (Decimal(october), Decimal(november))


def _una_tantum(
    month: int, level: str = "4", hired: date = _ALWAYS, hours: str = "39"
) -> Decimal:
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2027, month=month),
            payment_date=date(2027, month, 27),
            level_code=level,
            employment_period=EmploymentPeriod(hired),
            weekly_hours=WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(39)),
            contract_type=Permanent(),
            category=None,
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=None,
        ),
    )
    events, _ = una_tantum_events(request, load_ccnl(_ID), RunKind.REGULAR)
    return sum((e.amount for e in events), Decimal(0))


@pytest.mark.census("autoscuole-unasca")
def test_level_four_is_paid_500_and_400() -> None:
    """January 500, February nothing, March 400."""
    paid = [_una_tantum(month) for month in (1, 2, 3)]

    assert paid == [Decimal(500), Decimal(0), Decimal(400)]


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "total"),
    [
        ("Q", "1333.33"),
        ("5", "1040.00"),
        ("4", "900.00"),
        ("3", "833.33"),
        ("2", "793.33"),
        ("1", "666.66"),
    ],
)
def test_the_two_installments_make_the_table(level: str, total: str) -> None:
    """January and March together are the amount of the level on p. 9."""
    assert _una_tantum(1, level) + _una_tantum(3, level) == Decimal(total)


@pytest.mark.census("autoscuole-unasca")
def test_a_hire_within_the_vacancy_takes_its_months() -> None:
    """Hired 1 June 2025: 17 of the 34 months, 250; half time 125; later 0."""
    hired = date(2025, 6, 1)
    amounts = (
        _una_tantum(1, hired=hired),
        _una_tantum(1, hired=hired, hours="19.5"),
        _una_tantum(1, hired=date(2026, 11, 2)),
    )

    assert amounts == (Decimal(250), Decimal(125), Decimal(0))
