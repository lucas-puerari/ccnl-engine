"""SMI clothing duties, signed 2022 PDF pp. 121 and 123.

Level 3 March 2026 ERN EUR 1,853.17 times 10.22% is EUR 189.39.
The premium is not paid to a worker without this clothing role.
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
    ("role", "amount"),
    [("abbigliamento_utilitari_volanti", [Decimal("189.39")]), (None, [])],
    ids=["clothing-utility", "no-special-duties"],
)
def test_only_the_clothing_special_duties_get_ten_point_twenty_two(
    role: str | None, amount: list[Decimal]
) -> None:
    """The signed supplement is restricted to the declared clothing duty."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        roles=frozenset({role}) if role else frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=worker, year=2026, month=3)
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning"
        and "SMI_ABBIGLIAMENTO_UTILITARI" in item.item_id
    ] == amount
