"""Art. 85, signed 2022 PDF p. 91: 1.64% of the national pay hourly.

At level 3 in March 2026 the national monthly amount is EUR 1853.17;
eight hours of staggered shifts earn 1853.17 / 173 x 8 x .0164 = EUR 1.41.
Eight ordinary squad hours instead earn EUR 1.18 at 1.38%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment
from ccnl_engine.events import ShiftKind, ShiftWorkEvent
from ccnl_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("roles", "expected"),
    [
        pytest.param(frozenset({"staggered_shift"}), Decimal("1.41"), id="staggered"),
        pytest.param(frozenset(), Decimal("1.18"), id="ordinary-squad"),
    ],
)
def test_staggered_shift_does_not_change_the_squad_rate(
    roles: frozenset[str], expected: Decimal
) -> None:
    """The art. 85 rate is restricted to the old staggered-shift arrangement."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=new_hire(2026),
        roles=roles,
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
            ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=ShiftKind.DAY),
        ),
    )
    assert (
        sum(
            (item.amount for item in result.pay_items if "_evt0" in item.item_id),
            Decimal(0),
        )
        == expected
    )
