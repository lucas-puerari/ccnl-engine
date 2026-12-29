"""2024 signed renewal arts. 45 and 45 bis, PDF pp. 4-5.

Only increments maturing 'a far data dal 1 gennaio 2025' use the new
amount. For a hire on 1 January 2020, two steps mature in 2022 and 2024,
and a third in 2026. Wood D: 2 x EUR 9.296 + EUR 14.296 = EUR 32.888,
rounded once to EUR 32.89. Stone 5: 2 x EUR 7.75 + EUR 12.75 = EUR 28.25.
These are not the special maximum-five cohort from 31 December 2024.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("level", "subsector", "monthly"),
    [("D", "legno", "32.89"), ("5", "lapidei", "28.25")],
)
def test_older_steps_keep_their_pre_2025_value(
    level: str, subsector: str, monthly: str
) -> None:
    """The 2025 rise is prospective for each sector's own level ladder."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(10), subsector=subsector),
        category=WorkerCategory.OPERAIO,
        month=11,
    )
    assert amounts(result, "seniority_") == [Decimal(monthly)]


@pytest.mark.parametrize(
    ("level", "subsector", "monthly"),
    [("D", "legno", "14.30"), ("5", "lapidei", "12.75")],
)
def test_new_biennium_uses_post_2025_level_amount(
    level: str, subsector: str, monthly: str
) -> None:
    """2024 renewal pp. 4-5: the first 2026 step uses the new tariff."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(10), subsector=subsector),
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    assert amounts(result, "seniority_") == [Decimal(monthly)]
