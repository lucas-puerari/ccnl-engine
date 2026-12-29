"""SMI signed 2022 art. 61, PDF p. 77; renewal level 3, PDF p. 37.

For an injury of 4 March 2026 ending on 13 March, the three waiting
days cost the employer 3 x 1853.17 / 26 = EUR 213.83. The six INAIL
days' indemnity is 1853.17 / 173 x 40 x 60% x 13 / 12 = EUR 278.51.
The employer also pays the positive difference to the net normal pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_first_day_through_recovery_is_covered() -> None:
    """The first three days are paid; the INAIL days get a net top-up."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 13)),),
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_crnz")
    ] == [Decimal("213.83")]
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_inail")
    ] == [Decimal("278.51")]
    assert (
        next(item.amount for item in result.pay_items if item.item_id.endswith("_intg"))
        > 0
    )
