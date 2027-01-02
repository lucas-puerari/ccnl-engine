"""Cemento art. 48 (CCNL 2025, PDF pp. 139-141).

Five biennial increments at most, by professional area and level: esecutiva 1°
7,70; 8,30 and 8,50; specialistica 8,90, 9,10, 9,30; concettuale 9,80, 10,70,
11,00; direttiva 11,50, 13,00, 14,80.  They start "dal primo giorno del mese
immediatamente successivo" to the biennium.  The table prints the second pair
under "specialistica" as well: 8,30 and 8,50 are read as the qualificata.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pay_item.facade import SeniorityEarning
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("cemento-calce-gesso-industria")
@pytest.mark.parametrize(
    ("level", "step"),
    [
        ("AE1", "7.70"),
        ("AQ1", "8.30"),
        ("AQ2", "8.50"),
        ("AS1", "8.90"),
        ("AS2", "9.10"),
        ("AS3", "9.30"),
        ("AC1", "9.80"),
        ("AC2", "10.70"),
        ("AC3", "11.00"),
        ("AD1", "11.50"),
        ("AD2", "13.00"),
        ("AD3", "14.80"),
    ],
)
@pytest.mark.parametrize(
    ("hired", "steps"),
    [(date(2022, 1, 1), 2), (date(2012, 1, 1), 5)],
    ids=["two-biennia", "five-at-most"],
)
def test_the_increments_of_each_level(
    level: str, step: str, hired: date, steps: int
) -> None:
    """March 2026."""
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id="cemento-calce-gesso-industria",
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ),
    )

    paid = [i.amount for i in result.pay_items if isinstance(i, SeniorityEarning)]
    assert sum(paid, Decimal(0)) == Decimal(step) * steps
