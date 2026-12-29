"""2024 signed renewal art. 54(21), PDF p. 4.

From 1 January 2025 apprentices, including ongoing trainees, earn EUR 8
for each two-year step. DECLARED READING: the ongoing trainee keeps earlier
service toward the biennium, rather than restarting from 2025. A trainee
hired on 1 January 2024 completes two years in January 2026 and receives
EUR 8 monthly in March 2026. Starting service in 2025 instead would cost
EUR 96 in the twelve months of 2026, before other pay institutes.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("level", "sector", "track"),
    [("D", "legno", "gruppo_2_legno"), ("5", "lapidei", "gruppo_2_lapidei")],
)
def test_ongoing_apprentice_earns_eight_euros_after_two_years(
    level: str, sector: str, track: str
) -> None:
    """The printed EUR 8 amount is the same in wood and stone."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(26, track=track),
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
        employer=EmployerProfile(headcount=Headcount(10), subsector=sector),
    )
    assert amounts(result, "seniority_") == [Decimal("8.00")]


@pytest.mark.parametrize(
    ("level", "sector", "track"),
    [("D", "legno", "gruppo_2_legno"), ("5", "lapidei", "gruppo_2_lapidei")],
)
def test_ongoing_apprentice_earns_two_eight_euro_steps(
    level: str, sector: str, track: str
) -> None:
    """2024 renewal p. 4: two biennia earn EUR 8 + EUR 8 = EUR 16."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(50, track=track),
        employment_period=EmploymentPeriod(date(2022, 1, 1)),
        employer=EmployerProfile(headcount=Headcount(10), subsector=sector),
    )
    assert amounts(result, "seniority_") == [Decimal("16.00")]
