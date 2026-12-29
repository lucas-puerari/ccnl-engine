"""Impiegati agricoli: the dismissal notice by the cohort of the hire.

Art. 51 (PDF pp. 47-48) sets three ladders for the impiegati of the 4th to
6th category: before 1 December 2012 (1, 3, 5, 7, 9 months), from 1
December 2012 (1, 3, 5, 7) and from 7 July 2021 (1, 2, 4, 6), by service up
to 2, 5, 10 (and 15) years.  Level 6 dismissed on 31 January 2026:

- hired on 1 January 2025, 13 months: one month;
- hired on 1 January 2022, four years: two months (the 2021 cohort);
- hired on 1 January 2015, eleven years: seven months (the 2012 cohort);
- hired on 1 January 2005, 21 years: nine months.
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)

_ENDED = date(2026, 1, 31)


@pytest.mark.census("impiegati-tecnici-agricoli")
@pytest.mark.parametrize(
    ("hired", "months"),
    [
        (date(2025, 1, 1), Decimal(1)),
        (date(2022, 1, 1), Decimal(2)),
        (date(2015, 1, 1), Decimal(7)),
        (date(2005, 1, 1), Decimal(9)),
    ],
    ids=["2021_cohort_first_band", "2021_cohort", "2012_cohort", "earlier_cohort"],
)
def test_the_hire_date_selects_the_ladder(hired: date, months: Decimal) -> None:
    """The months of notice of the cohort and the service of the worker."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=_ENDED,
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    _ENDED,
                    ended_by=TerminationCause.DISMISSAL,
                    just_cause=False,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ENDED),)),
        )
    )
    (decision,) = (
        d for d in result.decisions if d.reason_code == "notice_indemnity_due"
    )

    assert decision.inputs["indemnity_months"] == months
