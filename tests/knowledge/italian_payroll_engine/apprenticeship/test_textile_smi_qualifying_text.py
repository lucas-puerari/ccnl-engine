"""SMI art. 31 A, signed 2022 PDF p. 45: actual work of qualifying apprentices.

Level 3 ERN in March 2026 is EUR 1,853.17; the four successive
12-month shares are 60% EUR 1,111.90, 70% EUR 1,297.22,
80% EUR 1,482.54 and 90% EUR 1,667.85. These are whole months of
actual work, not employer-led or external training hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    Apprentice,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("months", "expected"),
    [(0, "1111.90"), (12, "1297.22"), (24, "1482.54"), (36, "1667.85")],
    ids=["year-1", "year-2", "year-3", "year-4"],
)
def test_actual_work_percentage_by_year(months: int, expected: str) -> None:
    """The rate advances exactly at the start of each subsequent year."""
    employment = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact(
            months=months,
            as_of=date(2026, 3, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
        ),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Apprentice(months_elapsed=months, track="qualifica_diploma"),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment, year=2026, month=3)
    base = (
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("base_salary")
    )
    assert sum(base, Decimal(0)) == Decimal(expected)
