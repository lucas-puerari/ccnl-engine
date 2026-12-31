"""Reference-level pay on dual tracks and the declared Recapito progression."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    EmploymentPeriod,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_FEDERCASA = "federcasa"
_FOOD = "alimentari-pmi-unionalimentari"
_RECAPITO = "recapito-corrispondenza-fise"
_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_THIRD = ApprenticeshipProgramme.THIRD_LEVEL


@pytest.mark.parametrize(
    ("agreement", "level", "programme", "expected"),
    [
        pytest.param(
            _FEDERCASA, "C1", _FIRST, "422.30", marks=pytest.mark.census(_FEDERCASA)
        ),
        pytest.param(
            _FEDERCASA, "C1", _THIRD, "875.32", marks=pytest.mark.census(_FEDERCASA)
        ),
        pytest.param(_FOOD, "4", _FIRST, "403.12", marks=pytest.mark.census(_FOOD)),
        pytest.param(_FOOD, "4", _THIRD, "741.35", marks=pytest.mark.census(_FOOD)),
    ],
    ids=[f"{a}-{p}" for a in (_FEDERCASA, _FOOD) for p in (_FIRST, _THIRD)],
)
def test_dual_rates(
    agreement: str, level: str, programme: ApprenticeshipProgramme, expected: str
) -> None:
    """Of 156 hours, pay 80 at 45% of C1 or 4, or at full pay of C3 or 6."""
    result = commercio_run(
        ccnl_id=agreement,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(
            0,
            programme=programme,
            hours=DualHours(Decimal(76), Decimal(0), Decimal(80)),
            programme_months=24,
        ),
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
    )
    assert amounts(result, "base_salary") == [Decimal(expected)]


@pytest.mark.census("recapito-corrispondenza-fise")
def test_recapito_halfway() -> None:
    """Destination 2 is paid as 3 before month 18, then as 3S."""
    for months, expected in [(17, "1651.29"), (18, "1752.16")]:
        result = commercio_run(
            ccnl_id=_RECAPITO,
            level_code="2",
            category=WorkerCategory.OPERAIO,
            contract_type=Apprentice(months, hired_on_unemployment_benefit=False),
            employment_period=EmploymentPeriod(
                date(2024, 10 if months == 17 else 9, 1)
            ),
        )
        assert amounts(result, "base_salary") == [Decimal(expected)]
