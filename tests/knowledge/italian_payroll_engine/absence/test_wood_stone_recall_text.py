"""2014 signed CCNL art. 74 p. 66: recall suspends work and keeps the job.

Five days from 2 to 6 March 2026: wood D monthly EUR 1,639.71, daily
EUR 1,639.71 / 26. The statutory two-month INPS indemnity, including the
13th (art. 47), is EUR 1,639.71 * 5 / 26 * 13 / 12 = EUR 341.61.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import MilitaryRecallEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_recall_to_arms_keeps_statutory_indemnity() -> None:
    """The employer advances the statutory indemnity for an operaio."""
    result = commercio_run(
        MilitaryRecallEvent(date(2026, 3, 2), date(2026, 3, 6)),
        month=3,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("315.33")]
    indemnities = [
        item.amount for item in result.pay_items if item.kind == "maternity_item"
    ]
    assert indemnities == [Decimal("341.61")]
