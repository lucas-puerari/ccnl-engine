"""Fiavet signed 2019 arts. 64, 68 and 71, pp. 33-35."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("programme", "months", "expected"),
    [
        (ApprenticeshipProgramme.FIRST_LEVEL, 10, "533.22"),
        (ApprenticeshipProgramme.FIRST_LEVEL, 13, "533.22"),
        (ApprenticeshipProgramme.FIRST_LEVEL, 26, "687.04"),
        (ApprenticeshipProgramme.FIRST_LEVEL, 39, "738.31"),
        (ApprenticeshipProgramme.THIRD_LEVEL, 13, "892.13"),
    ],
    ids=["first-year", "second-year", "third-year", "fourth-year", "higher"],
)
def test_only_employer_work_takes_the_contractual_rate(
    programme: ApprenticeshipProgramme, months: int, expected: str
) -> None:
    """EUR 1640.69 x (100 work hours x rate + 20 x 10%) / 160 total hours."""
    apprentice = Apprentice(
        months,
        programme=programme,
        hours=DualHours(Decimal(40), Decimal(20), Decimal(100)),
    )
    result = run(
        "regular", 3, ccnl=_AGREEMENT, employment={"contract_type": apprentice}
    )
    assert amount(result, "base_salary_2026-03-regular") == Decimal(expected)


@pytest.mark.parametrize(
    ("track", "level", "cap", "expected"),
    [
        ("standard", "4", 36, "1476.62"),
        ("level_6", "6", 24, "1239.78"),
        ("reservations_operator", "3", 48, "1651.81"),
    ],
    ids=["standard", "level-6", "reservations"],
)
def test_professionalising_duration_and_final_training_month(
    track: str, level: str, cap: int, expected: str
) -> None:
    """Before the agreed end: 90% of 1640.69, 85% of 1458.56, or 95% of 1738.75."""
    rule = next(t for t in load_ccnl(_AGREEMENT).apprenticeship if t.name == track)
    assert isinstance(rule, ApprenticeshipPercentage)
    assert rule.maximum_months == cap
    assert level in rule.destination_levels
    hired = date(2023, 5, 1) if cap == 48 else date(2025, 1, 1)
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        hired=hired,
        employment={
            "level_code": level,
            "contract_type": Apprentice(cap - 1, track=track),
        },
    )
    assert amount(result, "base_salary_2026-03-regular") == Decimal(expected)
