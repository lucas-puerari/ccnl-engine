"""Laterizi art. 23 (CCNL of 12 February 2020, PDF p. 40): the hourly quota.

"la quota oraria della retribuzione mensile si ottiene dividendo l'importo
per 174.  Per quanto concerne gli addetti ai lavori discontinui con 50 ore
settimanali di lavoro, la quota oraria si ottiene dividendo l'importo mensile
per 217,5.  Per i lavoratori con orario inferiore alle 50 ore settimanali il
coefficiente 217,5 sarà proporzionalmente ridotto."  Level D, March 2026:
minimo and contingenza 1,379.12 + 515.99 = 1,895.11; ten hours at the plain
hourly quota are 108.91 over 174, 87.13 over 217.5 and, for a week of 45
hours, 96.81 over 195.75.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.employment.fact.inputs import WeeklyHours
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from ccnl_engine.working_time.inputs import OvertimeEvent

pytestmark = pytest.mark.census("laterizi-industria-f021")

_HIRED = date(2025, 1, 1)


@pytest.mark.parametrize(
    ("week", "amount"),
    [(None, "108.91"), (50, "87.13"), (45, "96.81")],
    ids=["ordinary", "discontinuous-50", "discontinuous-45"],
)
def test_the_hourly_quota_of_the_week(week: int | None, amount: str) -> None:
    """Ten hours at the hourly quota of the worker's normal week."""
    stated = (
        {} if week is None else {"full_time_weekly_hours": WeeklyHours(Decimal(week))}
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="laterizi-industria-f021",
                level_code="D",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                **stated,  # type: ignore[arg-type]
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(
                    OvertimeEvent(
                        date(2026, 3, 10), Decimal(10), multiplier=Decimal(1)
                    ),
                )
            ),
        )
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal(amount)]
