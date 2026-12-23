"""Logistica, a month of a leave without pay.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 21 c. 4 (p. 43), family leave: "non ha diritto a retribuzione alcuna";
- art. 26 c. 3 (p. 47), leave of a worker treated for alcoholism: "non
  decorrerà retribuzione";
- art. 31 c. 1 (p. 49), licence withdrawn: the post is kept for six months
  "senza percepire retribuzione alcuna";
- art. 54 c. 2 (p. 65), leave of a worker treated for addiction: "senza
  corresponsione della retribuzione".

July 2026, hired in 2025.  C3: 1,971.61 of minimo, 50.00 of EPA and 10.04 of
the EDR of 2021, 2,031.65.  3rd Super: 2,010.37, the 10.00 of the EDR in it.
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
from ccnl_engine.events import AbsenceEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_START = date(2025, 1, 1)
_PAY = {"3S": Decimal("2010.37"), "C3": Decimal("2031.65")}


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("ccnl_id", "level"),
    [
        ("logistica-trasporto-confetra", "3S"),
        ("logistica-trasporto-confetra-viaggiante", "C3"),
    ],
)
def test_a_month_of_the_leave_pays_nothing(ccnl_id: str, level: str) -> None:
    """The whole month is deducted, the EDR of 2021 included."""
    leave = AbsenceEvent(
        date(2026, 7, 1),
        Decimal(184),
        end_date=date(2026, 7, 31),
        working_days=23,
        suspends_accrual=True,
        no_pay_due=True,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 31),
            facts=PeriodFacts(events=(leave,)),
            employment=Employment(
                ccnl_id=ccnl_id,
                roles=frozenset(),
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_START, None),
                seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
        )
    )

    assert result.period_gross == result.unpaid_absence_deduction == _PAY[level]
    assert result.period_net == Decimal(0)
