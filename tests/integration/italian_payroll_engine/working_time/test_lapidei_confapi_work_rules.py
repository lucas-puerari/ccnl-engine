"""Materiali da costruzione Confapi, lapidei: overtime, trasferta, sickness.

Testo definitivo of 9 September 2025.  Art. 19 (PDF p. 82), Lapidei:
"Lavoro straordinario 30%", "Lavoro straordinario effettuato nel 6° giorno
40%", on the hourly quota of art. 24 (elements over 174).  Art. 36,
Disciplina Lapidei (p. 117): a mission over 24 hours pays "una indennità pari
al 20% della retribuzione giornaliera", the daily pay over 25 (maintainer
decision of 2026-12-06, worker-favourable reading).  Art. 51 (pp. 145-147):
100% for 180 days, 50% to the 360th, 180 + 180 over 18 months.

Level 5, January 2026: 2014.85 minimum, EDR 10.33 out of the hourly base.
Four overtime hours: 4 x 2014.85 / 174 x 1.30 = 60.21; two on the sixth day:
2 x 11.5796 x 1.40 = 32.42.  A two-day mission of 30 hours with two travel
hours a day: 2 x (20% x 2025.18 / 25 + 2 x 2025.18 / 174) = 78.96 (daily rounding).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_LAPIDEI = "materiali-costruzione-lapidei-confapi"


def _items() -> dict[str, Decimal]:
    events = (
        OvertimeEvent(date(2026, 1, 15), Decimal(4)),
        OvertimeEvent(date(2026, 1, 17), Decimal(2), kind=OvertimeKind.SATURDAY),
        TravelAllowanceEvent(
            event_date=date(2026, 1, 20),
            days=2,
            outside_municipality=True,
            meals_lodging="none",
            mission_hours=Decimal(30),
            travel_hours=Decimal(2),
        ),
    )
    result = regular_period(
        employment=Employment(
            ccnl_id=_LAPIDEI,
            level_code="5",
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        current_year=employment_only(),
        events=events,
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_overtime_and_the_sixth_day() -> None:
    """30% on a weekday, 40% on the sixth day."""
    items = _items()
    assert (items["evt0"], items["evt1"]) == (Decimal("60.21"), Decimal("32.42"))


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_a_mission_past_24_hours_pays_the_diaria_and_the_travel_hours() -> None:
    """20% of the daily pay over 25 a day, travel hours at 100%."""
    assert _items()["evt2"] == Decimal("78.96")
