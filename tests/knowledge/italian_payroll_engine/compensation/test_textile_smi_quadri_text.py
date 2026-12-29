"""SMI art. 118, signed 2022 PDF p. 111: quadri function allowance.

Level 8 earns EUR 2,457.72 monthly in March 2026; the function
allowance adds EUR 51.65, for EUR 2,509.37 before other items.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_level_eight_gets_the_monthly_function_allowance() -> None:
    """The signed 51.65 belongs only to the quadro, not other grades."""
    quadro = regular_period(ccnl_id="tessile-smi", level_code="8", year=2026, month=3)
    worker = regular_period(ccnl_id="tessile-smi", level_code="3", year=2026, month=3)
    assert quadro.period_gross == Decimal("2509.37")
    assert worker.period_gross == Decimal("1853.17")
    assert [item.amount for item in quadro.pay_items if "IND_FUN" in item.item_id] == [
        Decimal("51.65")
    ]
    assert not [item for item in worker.pay_items if "IND_FUN" in item.item_id]
