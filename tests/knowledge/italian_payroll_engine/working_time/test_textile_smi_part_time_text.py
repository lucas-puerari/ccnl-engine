"""SMI art. 40 C, 2022 PDF p. 61, renewed 2024 PDF p. 13.

Level 3 in March 2026: ERN EUR 1,853.17 / 173 = EUR 10.712.
Four supplementary hours at 124% pay EUR 53.13; four moved hours
at 15% pay EUR 6.43; four added hours at 124% pay EUR 53.13.
The 2022 text had 15% for both elastic changes; the renewal changed only
increased hours to 24% (2022 PDF p. 61; renewal PDF p. 13).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.SUPPLEMENTARY, "53.13"),
        (OvertimeKind.ELASTIC_PLACEMENT, "6.43"),
        (OvertimeKind.ELASTIC_INCREASE, "53.13"),
    ],
    ids=["supplementary-24", "elastic-placement-15", "elastic-increase-24"],
)
def test_four_hours_of_a_part_time(kind: OvertimeKind, amount: str) -> None:
    """The signed flat percentage applies to each of four hours."""
    hired = date(2026, 1, 1)
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(hired, None),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    event = OvertimeEvent(date(2026, 3, 10), Decimal(4), kind=kind)
    result = regular_period(employment=worker, year=2026, month=3, events=(event,))
    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal(amount)
    ]
