"""Logistica art. 41 part II, the meetings outside the working hours (p. 58).

Read on the page image: in the units of up to fifteen employees "otto ore annue
retribuite per assemblee da tenersi fuori dell'orario di lavoro".  Eight hours
at the ordinary hourly quota, a 168th of the monthly pay without the EDR of
2021, and no premium, in June 2026:

- staff, level 3: (1,916.84 + 30.00) / 168 x 8 = 92.71;
- travelling, C3: (1,971.61 + 50.00) / 168 x 8 = 96.27.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _check(ccnl_id: str, level: str, paid: str) -> None:
    """Check what eight hours of meeting add, and that none is left out."""
    result = commercio_run(
        OvertimeEvent(date(2026, 6, 10), Decimal(8), kind=OvertimeKind.UNION_MEETING),
        month=6,
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )
    items = [i.amount for i in result.pay_items if i.item_id.endswith("evt0")]
    assert items == [Decimal(paid)]
    assert not [i for i in result.issues if i.capability == "overtime"]


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_meeting_of_the_staff() -> None:
    """Level 3: 92.71."""
    _check("logistica-trasporto-confetra", "3", "92.71")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_meeting_of_the_drivers() -> None:
    """Level C3: 96.27."""
    _check("logistica-trasporto-confetra-viaggiante", "C3", "96.27")
