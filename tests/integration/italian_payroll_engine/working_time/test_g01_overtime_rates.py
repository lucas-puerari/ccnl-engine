"""G01 overtime: the 48th weekly hour, ANCC art. 126 and Fiori art. 33.

``OvertimeEvent.weekly_hours_before`` counts every hour worked in the week:
the band 'eccedente la 48a ora' starts at 48.  Commercio art. 149, two hours
after 47: one at 15%, one at 20% (multiplier 1.175).  ANCC art. 126: 20%
up to the 48th hour, 35% on holidays, 55% at night; art. 121 ordinary night
25%.  Fiori art. 33: 30%, 55% beyond the 48th hour, 55% holiday, 70% night,
75% night-holiday; art. 31 holiday work 50%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period


def _multiplier(before: Decimal) -> Decimal:
    result = regular_period(
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        current_year=employment_only(),
        events=(
            OvertimeEvent(date(2026, 1, 15), Decimal(2), weekly_hours_before=before),
        ),
    )
    (decision,) = [
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    ]
    multiplier = decision.inputs["multiplier"]
    assert isinstance(multiplier, Decimal)
    return multiplier


@pytest.mark.parametrize(
    ("before", "multiplier"),
    [
        (Decimal(40), Decimal("1.15")),
        (Decimal(47), Decimal("1.175")),
        (Decimal(48), Decimal("1.20")),
    ],
)
def test_the_twenty_percent_starts_after_the_48th_hour(
    before: Decimal, multiplier: Decimal
) -> None:
    """Hours 41-48 at 15%, beyond at 20%."""
    assert _multiplier(before) == multiplier
