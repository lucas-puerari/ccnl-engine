"""SMI art. 60, signed 2022 PDF pp. 76-77: paid marriage leave.

A level 3 worker earns EUR 1,853.17 monthly in 2026. INPS owes an
operaio seven twenty-sixths, 1,853.17 x 7 / 26 = EUR 498.93;
the employer offsets the allowance while retaining the normal net pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import Employment
from ccnl_engine.events import DisabilityPermitEvent, InsuredPermitKind
from ccnl_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import regular_period

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("tessile-smi")


def _month(category: WorkerCategory, leave: bool) -> PeriodResult:
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=new_hire(2026),
        category=category,
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    days = tuple(date(2026, 9, day) for day in range(7, 22))
    event = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    return regular_period(
        employment=worker,
        year=2026,
        month=9,
        events=(event,) if leave else (),
    )


def test_fifteen_paid_days_for_an_impiegato() -> None:
    """The employer continues the full EUR 1,853.17 during the leave."""
    plain = _month(WorkerCategory.IMPIEGATO, False)
    wedding = _month(WorkerCategory.IMPIEGATO, True)
    assert wedding.period_gross == plain.period_gross == Decimal("1853.17")


def test_an_operaio_has_the_seven_day_inps_offset() -> None:
    """Seven twenty-sixths are advanced by INPS and offset by the employer."""
    plain = _month(WorkerCategory.OPERAIO, False)
    wedding = _month(WorkerCategory.OPERAIO, True)
    assert [i.amount for i in wedding.pay_items if i.item_id.endswith("_inps")] == [
        Decimal("498.93")
    ]
    assert wedding.period_net >= plain.period_net - Decimal("0.03")
