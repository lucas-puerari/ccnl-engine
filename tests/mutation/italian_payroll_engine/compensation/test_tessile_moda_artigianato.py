"""Tessile moda artigianato: holidays on a Sunday and the quadri level.

25 April 2027 is a Sunday.  Level 3, monthly pay 1,606.03: Art. 111 pays the
operaio 8 hours, 1,606.03 / 173 x 8 = 74.27; Art. 115 the impiegato 1/26,
61.77.  Art. 29: level 6S is the quadri.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.legal_scenario

_CCNL = "tessile-moda-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("category", "amount"),
    [(WorkerCategory.OPERAIO, "74.27"), (WorkerCategory.IMPIEGATO, "61.77")],
    ids=["operaio", "impiegato"],
)
def test_a_holiday_on_a_sunday(category: WorkerCategory, amount: str) -> None:
    """Art. 111: 8 hours; Art. 115: a twenty-sixth."""
    employment = Employment(
        ccnl_id=_CCNL,
        level_code="3",
        category=category,
        seniority=new_hire(2027),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )
    result = regular_period(
        employment=employment, year=2027, month=4, current_year=employment_only()
    )

    paid = [i.amount for i in result.pay_items if i.item_id.startswith("sunday_")]
    assert paid == [Decimal(amount)]
    assert "sunday_holiday_ccnl_clause" not in {lim.id for lim in result.limitations}


def test_level_6s_is_the_quadri() -> None:
    """Art. 29: '6° super - quadri'."""
    assert load_ccnl(_CCNL).level_by_code("6S").category is WorkerCategory.QUADRO
