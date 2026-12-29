"""Permits of the first-level apprentice of Metalmeccanica Federmeccanica.

Definitive text of 22 November 2025, first-level apprenticeship annex, art. 7
(p. 231): "All'apprendista sono riconosciute 4 settimane di ferie [...] e 40
ore a titolo di PAR".  Every other worker has 104 hours a year (Title III, art.
5, p. 113).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

_DUAL = DualHours(school=Decimal(80), company_training=Decimal(20), work=Decimal(60))


def _accrued(
    contract: Apprentice | None,
    level: str = "D2",
    week: tuple[int, int] | None = None,
) -> Decimal:
    result = run(9, apprentice=contract, level=level, week=week, hired=date(2026, 1, 1))
    balances = result.closing_state.accrual.leave.balances
    return sum((b.accrued for b in balances if b.bucket is LeaveBucket.ROL), Decimal(0))


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_the_permits_of_a_first_level_apprentice() -> None:
    """A month: 40 / 12 = 3.33 hours; 104 / 12 = 8.67 of the other workers.

    At 20 hours of 40 a week, 40 x 20 / 40 / 12 = 1.67.
    """
    first = Apprentice(
        8,
        track="qualifica",
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        school_year=2,
        hours=_DUAL,
    )
    assert round(_accrued(first), 2) == Decimal("3.33")
    assert round(_accrued(first, week=(20, 40)), 2) == Decimal("1.67")

    assert round(_accrued(None), 2) == Decimal("8.67")


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_the_ferie_up_to_sixteen_years() -> None:
    """A month: 30 / 12 = 2.5 working days with the role, 20 / 12 = 1.67 without."""
    first = Apprentice(
        8,
        track="qualifica",
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        school_year=2,
        hours=_DUAL,
    )

    def ferie(roles: frozenset[str]) -> Decimal:
        result = run(
            9, apprentice=first, level="D2", hired=date(2026, 1, 1), roles=roles
        )
        balances = result.closing_state.accrual.leave.balances
        days = (b.accrued for b in balances if b.bucket is LeaveBucket.FERIE)
        return round(sum(days, Decimal(0)), 2)

    young = frozenset({"apprendista_primo_livello_fino_16_anni"})
    assert ferie(young) == Decimal("2.50")
    assert ferie(frozenset()) == Decimal("1.67")
