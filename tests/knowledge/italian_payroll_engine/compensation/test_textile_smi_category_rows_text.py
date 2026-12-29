"""SMI classification: signed 2022 PDF pp. 128-130, 154, 156, 162-163.

Renewal p. 37 (January 2026): level 1 EUR 1469.68, level 2
EUR 1760.02, level 3 EUR 1853.17, 3 super EUR 1894.94, level 4
EUR 1938.95. Level 1 to 2 gains EUR 290.34 per month, 2 to 3
EUR 93.15, 3 super to 4 EUR 44.01. No automatic inkjet
promotion follows a fixed duration: autonomous operation is required.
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


def _base(level: str, roles: frozenset[str], started: date | None) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code=level,
            roles=roles,
            level_started_on=started,
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2023, 1, 1), None),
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


def test_inkjet_training_and_qualified_duty() -> None:
    """2022 pp. 154, 156: training is 3 super; autonomy makes it level 4."""
    training = frozenset({"cotton_inkjet_training"})
    qualified = frozenset({"cotton_inkjet_qualified"})
    assert _base("3", training, date(2025, 12, 1)) == Decimal("1894.94")
    assert _base("3", training, date(2025, 3, 1)) == Decimal("1894.94")
    assert _base("3S", qualified, None) == Decimal("1938.95")
    assert _base("3S", training, None) == Decimal("1894.94")


def test_knitwear_first_eighteen_months() -> None:
    """2022 pp. 128-130: knitwear circular or flat machines start at 2."""
    role = frozenset({"knitwear_circular_or_flat_machine"})
    assert _base("2", role, date(2024, 10, 1)) == Decimal("1760.02")
    assert _base("2", frozenset(), date(2024, 9, 1)) == Decimal("1760.02")


def test_knitwear_circular_machine_transition() -> None:
    """2022 pp. 128-130: after eighteen months in 2, the duty earns 3."""
    for role in (
        "knitwear_circular_or_flat_machine",
        "hosiery_circular_tube_machine",
        "hosiery_circular_machine_operation",
    ):
        roles = frozenset({role})
        assert _base("2", roles, date(2024, 10, 1)) == Decimal("1760.02")
        assert _base("2", roles, date(2024, 9, 1)) == Decimal("1853.17")


def test_medical_material_packaging_twelve_months() -> None:
    """2022 pp. 162-163: medical packaging passes from 1 to 2 at 12 months."""
    roles = frozenset({"medical_material_packaging"})
    assert _base("1", roles, date(2025, 4, 1)) == Decimal("1469.68")
    assert _base("1", roles, date(2025, 3, 1)) == Decimal("1760.02")
    assert _base("1", frozenset(), date(2025, 3, 1)) == Decimal("1469.68")
