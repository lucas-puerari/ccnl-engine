"""CED art. 111 lett. b (stesura 2022, PDF p. 84).

"Per i soli lavoratori che svolgono la propria prestazione lavorativa a turno
fisso notturno e/o festivo [...] un'indennità pari al 25% della retribuzione
di fatto di cui all'articolo 168."  Level 3, March 2026: 1,861.71 x 25% =
465.43.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("ced-assoced")
def test_the_fixed_night_or_holiday_shift_pays_a_quarter_more() -> None:
    """For the stated role."""
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id="ced-assoced",
            level_code="3",
            contract_type=Permanent(),
            seniority=new_hire(2026),
            roles=frozenset({"turno_fisso_notturno_festivo"}),
        ),
    )

    paid = sum(i.amount for i in result.pay_items if "turno_fisso" in i.item_id.lower())
    assert paid == Decimal("465.43")
