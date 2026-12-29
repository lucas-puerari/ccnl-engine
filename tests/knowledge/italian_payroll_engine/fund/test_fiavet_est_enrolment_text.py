"""FIAVET art. 161 cc. 2-3 (2019 text, p. 62): the Fondo EST enrolment fee.

"All'atto dell'iscrizione è dovuta al fondo una quota una tantum pari a
quindici euro per ciascun iscritto a carico del datore di lavoro" (full
time); "una quota di iscrizione pari a otto euro" (part time).

Hired on 2 March 2026: the March run charges the employer 10 EUR of the month
and the fee, 25.00 full time and 18.00 at 20 of 40 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")

_HIRED = date(2026, 3, 2)


@pytest.mark.parametrize(
    ("hours", "employer"),
    [(40, "25.00"), (20, "18.00")],
    ids=["full-time-15", "part-time-8"],
)
def test_the_hiring_month_charges_the_enrolment_fee(hours: int, employer: str) -> None:
    """The month's 10 EUR plus 15 full time or 8 part time."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="agenzie-viaggio-fiavet",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(10), contractual_funds=frozenset({"fondo_est"})
            ),
        )
    )
    (share,) = [
        e.amount for e in result.ledger_entries if e.entry_id.endswith("regular_er")
    ]
    assert share == Decimal(employer)
