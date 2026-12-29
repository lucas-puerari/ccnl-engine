"""Chapter VIII, signed 2022 PDF pp. 171-172: cotton sickness waiting pay.

At level 3 in March 2026 the national minimum is EUR 1,853.17
(renewal p. 37). One sick day is 1,853.17 / 26. The first three days
for each named occupation receive 3 x 1,853.17 / 26 x 2 / 3 = EUR 142.55.
The first short event and long illness receive 3 x 1,853.17 / 26 =
EUR 213.83; the next short event receives EUR 142.55. Roles are facts.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    "role",
    ["cotton_machine_printer", "cotton_spinning_assistant", "cotton_finishing_printer"],
)
def test_cotton_waiting_pay(role: str) -> None:
    """All three roles retain the general full rate for their first event."""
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
    # Point 11, T 171/R 20: first short event: 3 * 1853.17 / 26
    # = EUR 213.83 (previously 3 * 1853.17 / 26 * 2/3 = EUR 142.55).
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_crnz")] == [
        Decimal("213.83")
    ]


@pytest.mark.parametrize(
    "role",
    ["cotton_machine_printer", "cotton_spinning_assistant", "cotton_finishing_printer"],
)
@pytest.mark.parametrize(
    ("second_ends", "second_expected"),
    [
        (date(2026, 3, 13), Decimal("142.55")),
        (date(2026, 3, 15), Decimal("142.55")),
        (date(2026, 3, 16), Decimal("213.82")),
    ],
)
def test_cotton_better_waiting_rate(
    role: str, second_ends: date, second_expected: Decimal
) -> None:
    """The long event gets full waiting pay, the short one two thirds.

    Renewal p. 20 gives 100% on a long event; 2022 p. 171
    gives two thirds otherwise. At 1853.17 / 26, both waiting periods
    together are 6 x 1853.17 / 26 = 427.65. The engine allocates rounded
    daily shares: 213.83 to the first, 213.82 to the second long period;
    independent rounding of three days would give 213.83 twice.
    """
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
        events=(
            SicknessEpisode(
                "first",
                date(2026, 3, 2),
                date(2026, 3, 4),
                short_absence_exempt=False,
            ),
            SicknessEpisode("second", date(2026, 3, 11), second_ends),
        ),
    )
    # T 171/R 20: first three days of a second short illness each pay
    # 1853.17 / 26 * 2/3 = EUR 47.52, total EUR 142.55; if > 5
    # days, general 100% beats two thirds: EUR 213.83 for days 1-3.
    # At exactly 5 days the second event still gets EUR 142.55;
    # at 6 days it gets the better general EUR 213.82. The full-rate
    # second share rounds down after allocating EUR 213.83 to the first.
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_crnz")] == [
        Decimal("213.83"),
        second_expected,
    ]
