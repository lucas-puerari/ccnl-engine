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
Once the assignment becomes definitive the caller states the higher level.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.compensation.change.rules import MonthSegment
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.pay_item.models import BaseSalaryEarning
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId

_HIGHER = (
    MonthSegment(date(2026, 3, 1), "6"),
    MonthSegment(date(2026, 3, 10), "5"),
    MonthSegment(date(2026, 3, 21), "6"),
)


def _base(ccnl_id: str, segments: tuple[MonthSegment, ...]) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl_id,
            level_code="6",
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
