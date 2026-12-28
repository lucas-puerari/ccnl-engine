"""Chapter VIII, signed 2022 PDF pp. 171-172: cotton sickness waiting pay.

At level 3 in March 2026 the national minimum is EUR 1,853.17
(renewal p. 37). One sick day is 1,853.17 / 26. The first three days
for each named occupation receive 3 x 1,853.17 / 26 x 2 / 3 = EUR 142.55.
The ordinary first short event instead receives 3 x 1,853.17 / 26 =
EUR 213.83. Roles are employee facts, not properties of the level.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment
from ccnl_engine.inputs import NoPensionFund, Permanent
from ccnl_engine.sickness.models import SicknessEpisode
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    "role",
    ["cotton_machine_printer", "cotton_spinning_assistant", "cotton_finishing_printer"],
)
def test_cotton_waiting_pay(role: str) -> None:
    """The signed chapter names three roles, each paid two thirds on days 1-3."""
    employment = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        roles=frozenset({role}),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=employment,
        year=2026,
        month=3,
        events=(SicknessEpisode("s", date(2026, 3, 9), date(2026, 3, 11)),),
    )
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_crnz")] == [
        Decimal("142.55")
    ]
