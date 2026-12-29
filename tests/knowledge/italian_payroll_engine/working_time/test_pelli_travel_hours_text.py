"""Pelli art. 50 (testo definitivo 22 December 2023, PDF pp. 83-84).

"Ai lavoratori occasionalmente mandati in trasferta, le ore di viaggio
eccedenti l'orario normale di lavoro verranno retribuite con il 100% del
minimo contrattuale di paga o stipendio"; the trasferta is a mission
"fuori dai limiti del Comune".  Level 4, January 2026: minimo 2000.26 over
173, 11.5622 an hour; three hours 34.69.  The expenses are refunded apart.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")


def _travel(hours: int, *, outside: bool = True) -> list[Decimal]:
    event = TravelAllowanceEvent(
        event_date=date(2026, 1, 20),
        days=1,
        outside_municipality=outside,
        meals_lodging="none",
        travel_hours=Decimal(hours),
    )
    result = regular_period(
        employment=Employment(
            ccnl_id="pelli-cuoio-industria-assopellettieri",
            level_code="4",
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        current_year=employment_only(),
        events=(event,),
    )
    return [i.amount for i in result.pay_items if "_evt" in i.item_id]


def test_each_travel_hour_pays_the_hourly_minimo() -> None:
    """3 x 2000.26 / 173 = 34.69; no daily allowance."""
    assert _travel(3) == [Decimal("34.69")]


def test_one_hour() -> None:
    """2000.26 / 173 = 11.56."""
    assert _travel(1) == [Decimal("11.56")]


def test_nothing_within_the_municipality() -> None:
    """Not a trasferta: the hours are not paid by art. 50."""
    assert sum(_travel(3, outside=False), Decimal(0)) == 0
