"""Consorzi di bonifica (SNEBI), Allegato A (CCNL 2025-2026, PDF pp. 157, 159).

Two tables of 2026 for parameter 100 (D100), "dipendenti in servizio al 15
luglio 2000" (p. 157): 1,513.09 from 1 January; "dipendenti in servizio dal 15
luglio 2000" (p. 159): 1,534.16.  The two headings both name the 15th: our
reading puts who was hired on that day in the later table.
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
from italian_payroll_engine.pay_item.facade import BaseSalaryEarning
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("consorzi-di-bonifica-snebi")
@pytest.mark.parametrize(
    ("hired", "minimum"),
    [
        (date(1999, 1, 1), "1513.09"),
        (date(2000, 7, 14), "1513.09"),
        (date(2000, 7, 15), "1534.16"),
        (date(2010, 1, 1), "1534.16"),
    ],
    ids=["before", "last-day-before", "the-15th", "after"],
)
def test_the_table_of_the_hiring_date(hired: date, minimum: str) -> None:
    """March 2026, level D100."""
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id="consorzi-di-bonifica-snebi",
            level_code="D100",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ),
    )

    (base,) = [i for i in result.pay_items if isinstance(i, BaseSalaryEarning)]
    assert base.amount == Decimal(minimum)
