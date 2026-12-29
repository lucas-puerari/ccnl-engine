"""SMI art. 108, signed 2022 PDF pp. 106-107: clerk ferie by tenure.

Four weeks are 20 five-day leave days; beyond ten years add one day (21),
 beyond eighteen years five weeks (25). A 14-day month earns a twelfth.
At level 3 after ten years, four matured EUR 7.75 biennial steps add
EUR 31.00 to EUR 1,853.17. Then 21/12 x 8 x 1,884.17 / 173 = EUR 152.48.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _clerk(months: int, started: int = 1) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
        seniority=SeniorityFact(
            months=months,
            as_of=date(2026, 3, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
            apprenticeship_months=0,
        ),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(
            date(2026, 3, started), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
    )


@pytest.mark.parametrize(
    ("months", "days", "settlement"),
    [
        (120, "20", "145.22"),
        (121, "21", "152.48"),
        (216, "21", "152.48"),
        (217, "25", "181.52"),
    ],
)
def test_clerk_ferie_after_ten_and_eighteen_years(
    months: int, days: str, settlement: str
) -> None:
    """The date boundaries are strictly after the completed ten/eighteen years."""
    result = regular_period(employment=_clerk(months), year=2026, month=3)
    assert (
        next(b.accrued for b in result.leave_balances if b.bucket.value == "ferie")
        == Decimal(days) / 12
    )
    assert [
        i.amount for i in result.pay_items if i.kind == "leave_settlement_item"
    ] == [Decimal(settlement)]


def test_a_fourteen_day_clerk_month_is_credited() -> None:
    """Art. 108: a fraction of at least two weeks is a full twelfth."""
    result = regular_period(employment=_clerk(121, 18), year=2026, month=3)
    assert [
        i.amount for i in result.pay_items if i.kind == "leave_settlement_item"
    ] == [Decimal("152.48")]
