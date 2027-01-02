"""Funivie ANEF art. 19 and Allegato 3 (coordinated text, PDF pp. 28, 49).

"Per ogni biennio di anzianità di servizio [...] un aumento retributivo di
importo fisso" of Allegato 3, "fino ad un massimo di cinque bienni", paid
"dal primo giorno del mese immediatamente successivo a quello in cui si
compie il biennio".  Hired after 30 April 2016, so the transitional values of
Allegato 3.1 do not apply.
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

_ID = "funivie-anef"


def _steps_paid(level: str, hired: date, month: int) -> Decimal:
    result = regular_period(
        month=month,
        employment=Employment(
            ccnl_id=_ID,
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ),
    )
    return sum(
        (i.amount for i in result.pay_items if isinstance(i, SeniorityEarning)),
        Decimal(0),
    )


@pytest.mark.census("funivie-anef")
@pytest.mark.parametrize(
    ("level", "step"),
    [
        ("1S", "70.00"),
        ("1", "65.00"),
        ("2", "60.00"),
        ("3", "55.00"),
        ("4", "50.00"),
        ("5", "45.00"),
        ("6", "40.00"),
        ("7", "35.00"),
    ],
)
def test_two_biennia_of_each_level(level: str, step: str) -> None:
    """Hired on 1 January 2022: two completed biennia by March 2026."""
    assert _steps_paid(level, date(2022, 1, 1), 3) == Decimal(step) * 2


@pytest.mark.census("funivie-anef")
@pytest.mark.parametrize(("month", "amount"), [(3, "0"), (4, "50.00")])
def test_the_step_starts_the_month_after(month: int, amount: str) -> None:
    """The biennium of 15 March 2024 ends in March 2026: paid from April."""
    assert _steps_paid("4", date(2024, 3, 15), month) == Decimal(amount)
