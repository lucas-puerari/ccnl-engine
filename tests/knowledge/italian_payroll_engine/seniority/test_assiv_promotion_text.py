"""2013 arts. 32 and 111, pp. 41-42, 77: pay retained on promotion.

Level 5 has EUR 20.52 per step, level 4 EUR 21.13. Two matured
level-5 steps stay EUR 41.04 through June 2026 after a March promotion;
the third step in July reprices all three to EUR 63.39. The monthly
minimum of level 4 is EUR 1,468.88, EUR 75.01 above level 5.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.seniority.inputs import SeniorityPromotion
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _promoted(month: int, personal: bool = False) -> tuple[Decimal, Decimal, Decimal]:
    hired = date(2017, 6, 1)
    seniority = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    result = commercio_run(
        month=month,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact(
            seniority.months,
            seniority.as_of,
            seniority.source,
            promotion=SeniorityPromotion(date(2026, 3, 1), "5"),
        ),
        individual_elements=(
            IndividualElement(code="assegno_ad_personam", monthly=Decimal("40.00")),
        )
        if personal
        else (),
    )
    return (
        sum(amounts(result, "base_"), Decimal(0)),
        sum((i.amount for i in result.pay_items if "seniority" in i.kind), Decimal(0)),
        sum(amounts(result, "allowance_assegno_ad_personam"), Decimal(0)),
    )


def test_old_steps_hold_until_the_first_new_step() -> None:
    """The signed fixed values remain unchanged until the triennium ends."""
    assert _promoted(4)[:2] == (Decimal("1468.88"), Decimal("41.04"))
    assert _promoted(7)[:2] == (Decimal("1468.88"), Decimal("63.39"))


def test_the_excess_of_actual_pay_over_the_new_minimum_is_kept() -> None:
    """The caller's EUR 40 excess remains an actual personal element."""
    without = _promoted(4)
    with_excess = _promoted(4, personal=True)
    assert with_excess[0] == without[0]
    assert with_excess[2] == Decimal("40.00")
