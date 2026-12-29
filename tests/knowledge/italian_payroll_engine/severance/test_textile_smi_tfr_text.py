"""SMI art. 78, signed 2022 PDF pp. 87-88: TFR follows law 297/1982.

At level 3, EUR 1,853.17 / 13.5 = EUR 137.27185. The statutory
0.5% deduction on the rounded EUR 1,853 IVS base is EUR 9.27, so the
March 2026 TFR accrual is EUR 128.00.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_a_month_accrues_the_statutory_tfr() -> None:
    """The art. 78 law 297 base pays one quota less the IVS deduction."""
    employment = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        roles=frozenset(),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment, year=2026, month=3)
    assert [
        item.amount for item in result.pay_items if item.item_id.startswith("tfr_")
    ] == [Decimal("128.00")]
