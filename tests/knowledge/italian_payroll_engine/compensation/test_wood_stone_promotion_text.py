"""2014 arts. 45 and 45 bis, signed PDF pp. 42-45.

Wood: 'manterrà l'importo degli aumenti periodici già maturati'.
Stone: 'il valore degli scatti maturati sarà rivalutato ... al nuovo livello'.
Two steps from January 2022 and 2024, third in February 2026;
promotion in December 2025.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("level", "from_level", "subsector", "expected"),
    [("4", "5", "lapidei", "39.78"), ("D", "E", "legno", "31.34")],
)
def test_promotion_keeps_wood_steps_but_revalues_stone_steps(
    level: str, from_level: str, subsector: str, expected: str
) -> None:
    """Stone 3 x 13.26; wood 2 x 8.522 + 14.296, rounded once."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(10), subsector=subsector),
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact(
            74,
            date(2026, 3, 1),
            SenioritySource.EMPLOYER_RECORDS,
            promotion=SeniorityPromotion(date(2025, 12, 1), from_level),
        ),
    )
    assert amounts(result, "seniority_") == [Decimal(expected)]
