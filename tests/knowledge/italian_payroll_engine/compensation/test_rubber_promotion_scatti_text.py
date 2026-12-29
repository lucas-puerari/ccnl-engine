"""Art. 23, signed base PDF p. 51, keeps matured increments on promotion.

From I to H: three I increments, 3 * EUR 10.33 = EUR 30.99,
remain fixed; the next H increment adds EUR 11.88, total EUR 42.87.
Four existing I increments plus one new H increment total EUR 53.20,
not five repriced H increments (EUR 59.40).
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("hired", "expected"),
    [(date(2018, 1, 1), "42.87"), (date(2016, 1, 1), "53.20")],
)
def test_matured_i_scatti_stay_fixed_at_promotion_to_h(
    hired: date, expected: str
) -> None:
    """The level H scatto is used only for the next increment."""
    seniority = replace(
        SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        promotion=SeniorityPromotion(date(2025, 2, 1), "I"),
    )
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        hired=hired,
        employment={"level_code": "H", "seniority": seniority},
    )
    (scatti,) = (i for i in result.pay_items if i.item_id.startswith("seniority"))
    assert scatti.amount == Decimal(expected)
