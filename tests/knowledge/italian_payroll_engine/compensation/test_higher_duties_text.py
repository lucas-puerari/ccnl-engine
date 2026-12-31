"""Turismo art. 51 c. 2 and FIPE art. 58 c. 1: the pay of higher duties.

Turismo Federalberghi (2024 text, p. 35): "nel caso di assegnazione a
mansioni superiori il lavoratore ha diritto al trattamento corrispondente
all'attività svolta e l'assegnazione diviene definitiva [...] dopo sei mesi".
FIPE (CCNL of 8 February 2018, art. 58 c. 1): "il prestatore ha diritto al
trattamento corrispondente all'attività svolta; l'assegnazione stessa diviene
definitiva [...] dopo un periodo non superiore a tre mesi".

A level 6 worker does level 5 duties from Tuesday 10 to Friday 20 March 2026:
the month is paid by stretches (``month_segments``) at the CCNL daily quota
of 1/26, 16 Mondays to Saturdays at level 6 and 10 at level 5:
- Turismo: 1476.34 x 16/26 + 1557.44 x 10/26 = 908.52 + 599.02 = 1507.54;
- FIPE: 1458.31 x 16/26 + 1543.85 x 10/26 = 897.42 + 593.79 = 1491.21.
Industria turistica (renewal of 21 December 2024, art. 38, p. 21): "il
prestatore ha diritto al trattamento corrispondente all'attività svolta", on the
same days a C2 at C1: 1671.59 x 16/26 + 1771.21 x 10/26 = 1709.90.
Once the assignment becomes definitive the caller states the higher level.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.pay_item.models import BaseSalaryEarning
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_HIGHER = (
    MonthSegment(date(2026, 3, 1), "6"),
    MonthSegment(date(2026, 3, 10), "5"),
    MonthSegment(date(2026, 3, 21), "6"),
)


def _base(
    ccnl_id: str,
    segments: tuple[MonthSegment, ...],
    level: str = "6",
    subsector: str | None = None,
) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl_id,
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (base,) = [i for i in result.pay_items if isinstance(i, BaseSalaryEarning)]
    return base.amount


@pytest.mark.census("turismo-federalberghi")
def test_the_turismo_month_pays_the_higher_level_for_its_days() -> None:
    """Level 5 for 10 of 26 days, level 6 for the rest."""
    assert _base("turismo-federalberghi", ()) == Decimal("1476.34")
    assert _base("turismo-federalberghi", _HIGHER) == Decimal("1507.54")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_fipe_month_pays_the_higher_level_for_its_days() -> None:
    """Level 5 for 10 of 26 days, level 6 for the rest."""
    assert _base("pubblici-esercizi-fipe-angem", ()) == Decimal("1458.31")
    assert _base("pubblici-esercizi-fipe-angem", _HIGHER) == Decimal("1491.21")


@pytest.mark.census("agenzie-viaggio-fiavet")
def test_fiavet_prices_higher_duties_at_the_new_daily_rate() -> None:
    """2024 Art. 56, PDF p. 20: 1458.56 x 16/26 + 1538.68 x 10/26 = 1489.38."""
    assert _base("agenzie-viaggio-fiavet", ()) == Decimal("1458.56")
    assert _base("agenzie-viaggio-fiavet", _HIGHER) == Decimal("1489.38")


@pytest.mark.census("industria-turistica-federturismo")
def test_the_federturismo_month_pays_the_higher_level_for_its_days() -> None:
    """Level C1 for 10 of 26 days, level C2 for the rest."""
    ccnl, firm = "industria-turistica-federturismo", "strutture_alberghiere"
    higher = tuple(
        MonthSegment(s.starts_on, {"6": "C2", "5": "C1"}[s.level_code]) for s in _HIGHER
    )
    assert _base(ccnl, (), "C2", firm) == Decimal("1671.59")
    assert _base(ccnl, higher, "C2", firm) == Decimal("1709.90")
