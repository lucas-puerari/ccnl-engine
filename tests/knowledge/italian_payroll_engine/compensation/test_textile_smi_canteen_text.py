"""SMI signed 2022 art. 64, PDF p. 80: EUR 0.34 monthly in lieu of canteen.

The substitute applies when no canteen is provided, or the worker cannot
use it for service reasons. Otherwise it is not a cash earning.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("without_canteen", "amount"),
    [(True, [Decimal("0.34")]), (False, [])],
    ids=["no-canteen", "canteen-available"],
)
def test_monthly_substitute_for_an_unavailable_canteen(
    without_canteen: bool, amount: list[Decimal]
) -> None:
    """The signed monthly sum is not a daily 34-cent rate."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        roles=frozenset({"no_canteen_or_cannot_use"})
        if without_canteen
        else frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=worker, year=2026, month=3)
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning" and "SMI_NO_CANTEEN" in item.item_id
    ] == amount
