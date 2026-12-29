"""Edilizia ANCE trasferta: Art. 21 for the operai, Art. 56 for the impiegati.

Level 3 operaio, March 2026, no province: the hour of the Art. 24 point 3
elements is (1,452.56 + 519.16) / 173 = 11.397225; 8 hours away without an
overnight stay at 10%: 9.12, nothing with one.  Impiegato: 15% of 120 of
board and lodging, 18.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("ccnl", "category", "hours", "event", "amount"),
    [
        (
            "edilizia-ance",
            WorkerCategory.OPERAIO,
            Decimal(160),
            TravelAllowanceEvent(
                _DAY, 1, True, "none", overnight=False, worked_hours=Decimal(8)
            ),
            "9.12",
        ),
        (
            "edilizia-ance",
            WorkerCategory.OPERAIO,
            Decimal(160),
            TravelAllowanceEvent(_DAY, 1, True, "both", overnight=True),
            "0.00",
        ),
        (
            "edilizia-ance-impiegati",
            WorkerCategory.IMPIEGATO,
            None,
            TravelAllowanceEvent(
                _DAY, 1, True, "both", overnight=True, documented_expenses=Decimal(120)
            ),
            "18.00",
        ),
    ],
    ids=["operaio_day_trip", "operaio_overnight", "impiegato_overnight"],
)
def test_trasferta(
    ccnl: str,
    category: WorkerCategory,
    hours: Decimal | None,
    event: TravelAllowanceEvent,
    amount: str,
) -> None:
    """The diaria of the operai by the hour, the 15% of the impiegati."""
    result = regular_period(
        employment=Employment(
            ccnl_id=ccnl,
            level_code="3",
            category=category,
            seniority=SeniorityFact.since(
                date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=frozenset(),
        ),
        month=3,
        ordinary_hours_worked=None if hours is None else ContributableHours(hours),
        events=(event,),
    )
    (item,) = [
        i for i in result.pay_items if i.item_id.startswith("2026-03-regular_evt0")
    ]

    assert item.amount == Decimal(amount)
