"""Federmeccanica 22 November 2025: higher duties and the dual apprentices.

Minimi from 1 June 2026: D2 1,979.37, C3 2,211.43, B1 2,370.33.

Title II art. 3 (p. 74): higher duties are paid with "la differenza" to the
higher level.  A C3 with one scatto on the duties of a B1 from 10 to 19 June,
9 of the 26 days from Monday to Saturday: 2,211.43 x 17/26 + 2,370.33 x 9/26 =
1,445.94 + 820.50 = 2,266.44; scatti 29.64 x 17/26 + 32.43 x 9/26 = 19.38 +
11.23 = 30.61.  55.98 more than the 2,241.07 of the month.

First level (pp. 229-230): on the minimo of D2, 10% of the hours of training
in the firm and the share of the table on the hours of work.  With 80 hours of
school, 20 of training and 60 of work: at 55%, 1,979.37 x (20 x 10% + 60 x 55%)
/ 160 = 1,979.37 x 0.21875 = 432.99; 60% 470.10; 65% 507.21; 70% 544.33.

Third level (p. 234): 85% in the first half and 90% in the second, 90% for a
year or less.  C3 with the same hours: 2,211.43 x (2 + 51) / 160 = 732.54 and
2,211.43 x (2 + 54) / 160 = 774.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employment.apprentice.inputs import DualHours
from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    OPERAIO,
    paid,
    run,
)

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_HOURS = DualHours(school=Decimal(80), company_training=Decimal(20), work=Decimal(60))
_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_THIRD = ApprenticeshipProgramme.THIRD_LEVEL


def test_the_higher_duties() -> None:
    """Nine days of B1 in the month of a C3."""
    hired = date(2024, 1, 1)
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(60)),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            category=OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            month_segments=(
                MonthSegment(date(2026, 6, 1), "C3"),
                MonthSegment(date(2026, 6, 10), "B1"),
                MonthSegment(date(2026, 6, 20), "C3"),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert paid(result, "base_salary_2026-06-regular") == Decimal("2266.44")
    assert paid(result, "seniority_2026-06-regular") == Decimal("30.61")


def _apprentice(contract: Apprentice) -> Decimal:
    result = run(6, apprentice=contract, roles=frozenset(), hired=date(2026, 1, 1))
    return paid(result, "base_salary_2026-06-regular")


@pytest.mark.parametrize(
    ("track", "year", "amount"),
    [
        pytest.param("qualifica", 2, "432.99", id="qualification-2"),
        pytest.param("qualifica", 3, "470.10", id="qualification-3"),
        pytest.param("diploma", 2, "432.99", id="school-2"),
        pytest.param("diploma", 3, "470.10", id="school-3"),
        pytest.param("diploma", 4, "507.21", id="school-4"),
        pytest.param("diploma", 5, "544.33", id="school-5"),
        pytest.param("diploma_dopo_qualifica", None, "507.21", id="upgrade"),
        pytest.param("corso_integrativo", 1, "507.21", id="integrative-1"),
        pytest.param("corso_integrativo", 2, "544.33", id="integrative-2"),
        pytest.param("specializzazione_tecnica", None, "544.33", id="technical"),
    ],
)
def test_the_first_level_apprentice(track: str, year: int | None, amount: str) -> None:
    """The table of p. 230, by course and school year, on the D2 minimo."""
    contract = Apprentice(
        5, programme=_FIRST, track=track, school_year=year, hours=_HOURS
    )
    assert _apprentice(contract) == Decimal(amount)


@pytest.mark.parametrize(
    ("elapsed", "length", "amount"),
    [
        pytest.param(5, 24, "732.54", id="first-half"),
        pytest.param(13, 24, "774.00", id="second-half"),
        pytest.param(5, 12, "774.00", id="one-year"),
    ],
)
def test_the_third_level_apprentice(elapsed: int, length: int, amount: str) -> None:
    """The halves of the contract, on the minimo of the level sought."""
    contract = Apprentice(
        elapsed, programme=_THIRD, programme_months=length, hours=_HOURS
    )
    assert _apprentice(contract) == Decimal(amount)
