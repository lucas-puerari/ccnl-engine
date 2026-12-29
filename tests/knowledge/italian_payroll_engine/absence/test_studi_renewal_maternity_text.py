"""Studi renewal art. 113 p. 13 and transition p. 20: the target rises.

From 90% to 100% for leave taken after 4 December 2026. INPS includes
both extra-month twelfths in its whole indemnity, as in the older rule.
In February 2026 level 3 with two scatti earns 1,750.37: 90% target
1,575.33, 28 days of 80% * (1,750.37 * 14/12/30) = 1,524.77,
so employer adds 50.56. In February 2027 the unchanged minimum and
scatti are 1,770.37: INPS pays 1,542.19; at 100%, employer adds 228.18.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import InpsSicknessBase, MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


@pytest.mark.parametrize(
    ("year", "base", "inps", "top_up"),
    [(2026, "1750.37", "1524.77", "50.56"), (2027, "1770.37", "1542.19", "228.18")],
)
def test_february_leave_before_and_after_signature(
    year: int, base: str, inps: str, top_up: str
) -> None:
    """The pre-renewal 90% and the post-renewal 100% gross targets."""
    hired = date(2020, 1, 1)
    event = MaternityLeaveEvent(
        date(year, 2, 1), date(year, 2, 28), InpsSicknessBase(Decimal(base), Decimal(0))
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 2),
            payment_date=date(year, 2, 27),
            employment=Employment(
                ccnl_id="studi-professionali-confprofessioni",
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    lines = {
        item.item_id.rsplit("_", 1)[-1]: item.amount
        for item in result.pay_items
        if "_evt0_" in item.item_id
    }
    assert lines["inps"] == Decimal(inps)
    assert lines["intg"] == Decimal(top_up)
