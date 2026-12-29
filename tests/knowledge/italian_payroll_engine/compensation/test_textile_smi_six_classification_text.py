"""Six SMI classification clauses, 2022 PDF pp. 105, 119, 124, 139, 143, 168.

Renewal pp. 26-27 replaces the education floors from 11 November 2024;
renewal p. 37 ERN table gives January 2026 monthly bases: levels 1, 2, 3,
4, 5, 6 = EUR 1469.68, 1760.02, 1853.17, 1938.95, 2037.96, 2175.37.
Thus moving 1 to 2 gains EUR 290.34, 2 to 3 gains EUR 93.15,
3 to 4 gains EUR 85.78; master's over 5 gains EUR 137.41 monthly.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.pay_item.models import BaseSalaryEarning
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("tessile-smi")


def _base(
    level: str,
    role: str,
    *,
    started: date | None = None,
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code=level,
            roles=frozenset({role}),
            level_started_on=started,
            category=category,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(
                started
                if started is not None
                and role
                in {
                    "clothing_first_hire_simple_work",
                    "fishing_net_first_hire_simple_work",
                }
                else date(2023, 1, 1),
                None,
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, BaseSalaryEarning)
        ),
        Decimal(0),
    )


def test_felt_battuto_twelve_months_in_department() -> None:
    """PDF p. 143: veil stacking at level 2 with at least twelve months there."""
    role = "felt_battuto_veil_stacking"
    assert _base("1", role, started=date(2025, 3, 1)) == Decimal("1760.02")
    assert _base("1", role, started=date(2025, 4, 1)) == Decimal("1469.68")


def test_felt_weaving_eighteen_months_at_level_two() -> None:
    """PDF p. 139: loom duty is 2 for the first eighteen months, then 3."""
    role = "felt_weaving_machine"
    assert _base("2", role, started=date(2024, 9, 1)) == Decimal("1853.17")
    assert _base("2", role, started=date(2024, 10, 1)) == Decimal("1760.02")


def test_clothing_first_hire_nine_month_limit() -> None:
    """PDF p. 124: first hire doing simple work stays at 1 at most nine months."""
    role = "clothing_first_hire_simple_work"
    assert _base("1", role, started=date(2025, 6, 1)) == Decimal("1760.02")
    assert _base("1", role, started=date(2025, 7, 1)) == Decimal("1469.68")


def test_fishing_net_first_hire_twelve_month_limit() -> None:
    """PDF p. 168: first hire doing simple work stays at 1 at most twelve months."""
    role = "fishing_net_first_hire_simple_work"
    assert _base("1", role, started=date(2025, 3, 1)) == Decimal("1760.02")
    assert _base("1", role, started=date(2025, 4, 1)) == Decimal("1469.68")


def test_specialist_fresista_eighteen_months_at_level_three() -> None:
    """PDF pp. 119, 122: autonomous specialist starts at 3 and reaches 4."""
    role = "specialist_fresista"
    assert _base("3", role, started=date(2024, 9, 1)) == Decimal("1938.95")
    assert _base("3", role, started=date(2024, 10, 1)) == Decimal("1853.17")


def test_first_hire_education_floors_after_renewal() -> None:
    """Renewal pp. 26-27: relevant master's 6, bachelor 5, technical 4."""
    clerical = WorkerCategory.IMPIEGATO
    assert _base(
        "5", "first_hire_masters_relevant_level6", category=clerical
    ) == Decimal("2175.37")
    assert _base(
        "4", "first_hire_bachelors_relevant_level5", category=clerical
    ) == Decimal("2037.96")
    assert _base(
        "3", "first_hire_technical_vocational_relevant_level4", category=clerical
    ) == Decimal("1938.95")
    assert _base(
        "5", "first_hire_bachelors_relevant_level5", category=clerical
    ) == Decimal("2037.96")
    # The generic diploma floor of the 2022 art. 105 is superseded in 2024.
    assert _base(
        "4", "first_hire_diploma_relevant_pre_renewal", category=clerical
    ) == Decimal("1938.95")
