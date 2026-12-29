"""The una tantum of the Commercio renewal of 22 March 2024, art. 217.

2026 text, PDF pp. 228-230: "pari ad euro 350 sul IV livello lordi,
riparametrato sugli altri livelli", to the workers "in forza alla data di
sottoscrizione", "suddivisibile in 15 quote mensili, o frazioni [...] nel
periodo che va dal 1° gennaio 2022 al 31 marzo 2023", "la prima rata di 175
euro con la retribuzione di luglio 2024, la seconda rata di 175 euro con la
retribuzione di luglio 2025"; each rate Quadro 303,81, IV 175,00, VII
121,53, operatori di vendita I categoria 165,20.  Art. 208 counts as a whole
month "le frazioni di mese superiori o uguali a 15 giorni".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.rules import una_tantum_events
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_COMMERCIO = load_ccnl("commercio-confcommercio")
_ALWAYS = date(2020, 1, 1)


def _paid(
    hired: date = _ALWAYS,
    *,
    year: int = 2024,
    month: int = 7,
    level: str = "4",
    reduced: Decimal = Decimal(0),
) -> Decimal:
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=year, month=month),
            payment_date=date(year, month, 27),
            level_code=level,
            employment_period=EmploymentPeriod(hired),
            weekly_hours=None,
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            contract_type=Permanent(),
            category=None,
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=reduced,
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
        ),
    )
    events, _ = una_tantum_events(request, _COMMERCIO, RunKind.REGULAR)
    return sum((e.amount for e in events), Decimal(0))


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "amount"),
    [("Q", "303.81"), ("4", "175.00"), ("7", "121.53"), ("OV1", "165.20")],
)
def test_each_rate_of_the_table(level: str, amount: str) -> None:
    """July 2024 and July 2025 pay the rate of the level; June pays none."""
    rates = (
        _paid(level=level),
        _paid(level=level, year=2025),
        _paid(level=level, month=6),
    )

    assert rates == (Decimal(amount), Decimal(amount), Decimal(0))


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hired", "reduced", "amount"),
    [
        (date(2023, 1, 1), Decimal(0), "35.00"),
        (date(2023, 1, 17), Decimal(0), "35.00"),
        (date(2023, 1, 18), Decimal(0), "23.33"),
        (_ALWAYS, Decimal(3), "140.00"),
        (date(2024, 3, 25), Decimal(0), "0"),
    ],
    ids=["hired-january", "fifteen-days", "fourteen-days", "months-lost", "after"],
)
def test_the_fifteen_quotas(hired: date, reduced: Decimal, amount: str) -> None:
    """175 x months / 15; 15 days make a month; hired after 22 March: none."""
    assert _paid(hired, reduced=reduced) == Decimal(amount)
