"""Unionalimentari art. 29, panificazione (CCNL 2026, PDF p. 119).

"3) Lavoro domenicale (personale addetto alla produzione, confezionamento,
distribuzione e vendita del pane)" 90%, not cumulable.  Level P3B, March 2026:
(1,476.40 + 522.81) / 173 x 8 x 90% = 83.20.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("alimentari-pmi-unionalimentari")
def test_eight_sunday_hours_of_the_bread_staff() -> None:
    """The role selects the 90% row."""
    sunday = HolidayWorkEvent(
        date(2026, 3, 15), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
    )

    result = regular_period(
        month=3,
        events=(sunday,),
        employment=Employment(
            ccnl_id="alimentari-pmi-unionalimentari",
            level_code="P3B",
            category=WorkerCategory.OPERAIO,
            contract_type=Permanent(),
            seniority=new_hire(2026),
            roles=frozenset({"addetto_pane"}),
        ),
        employer=EmployerProfile(
            headcount=Headcount(20),
            subsector="panificazione_industriale",
            second_level_premium=False,
        ),
    )

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal("83.20")
