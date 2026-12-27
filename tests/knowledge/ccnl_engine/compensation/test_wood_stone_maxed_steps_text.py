"""2024 signed renewal arts. 45 and 45 bis PDF pp. 4-5.

A worker who already held five steps on 31 December 2024 gets EUR 5
on the last step, once, not EUR 5 on each of the five steps. The historical
step maturity dates are supplied through the worker's seniority fact and
this transitional additional EUR 5 through an individual element. Each
sector has its own ladder; neither is repriced from the new 2025 scale.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.compensation.individual.inputs import IndividualElement
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _gross(level: str, subsector: str, *, maxed: bool) -> Decimal:
    return commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2014, 1, 1)),
        individual_elements=(
            IndividualElement("scatto_maxed_2024", Decimal(5), absorbable=False),
        )
        if maxed
        else (),
    ).period_gross


def test_wood_maxed_five_steps_adds_once() -> None:
    """Art. 45 p. 4: a five-step wood D employee gets EUR 5 per month."""
    assert _gross("D", "legno", maxed=True) - _gross(
        "D", "legno", maxed=False
    ) == Decimal(5)


def test_stone_maxed_five_steps_adds_once() -> None:
    """Art. 45 bis p. 5: a five-step stone 5 employee gets EUR 5 per month."""
    assert _gross("5", "lapidei", maxed=True) - _gross(
        "5", "lapidei", maxed=False
    ) == Decimal(5)
