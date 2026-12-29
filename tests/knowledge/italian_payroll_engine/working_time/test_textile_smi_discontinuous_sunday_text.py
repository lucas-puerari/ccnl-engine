"""SMI art. 84, signed 2022 PDF p. 91.

A discontinuous worker without lodging, working Sunday with another
rest day, receives the 38% premium: eight hours at level 3 in March
2026 earn 8 x EUR 1,853.17 / 173 x 0.38 = EUR 32.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_a_discontinuous_worker_without_lodging_works_sunday() -> None:
    """The rest on another day does not cancel the 38% Sunday premium."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"discontinuous_no_lodging"}),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(
            HolidayWorkEvent(
                date(2026, 3, 8), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
            ),
        ),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("32.56")
