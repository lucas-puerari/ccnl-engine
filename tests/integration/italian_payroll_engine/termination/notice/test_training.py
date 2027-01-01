"""A resignation after the training the employer gave owes a longer notice.

CED art. 194: "il lavoratore stesso è tenuto ad una prestazione aggiuntiva
del preavviso di cui all'art. 193".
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
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_CED = "ced-assoced"
_R, _D = TerminationCause.RESIGNATION, TerminationCause.DISMISSAL


def _issues(level: str, hours: Decimal | None) -> set[str]:
    hired, ended = date(2024, 1, 1), date(2026, 3, 31)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=ended,
            employment=Employment(
                ccnl_id=_CED,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, ended, _R, just_cause=False, training_hours=hours
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(ended),)),
        )
    )
    return {i.code for i in result.issues if i.code.startswith("notice_")}


@pytest.mark.parametrize(
    ("level", "hours", "asked"),
    [("3", None, True), ("3", Decimal(0), False), ("6", None, False)],
)
def test_the_hours_are_asked_where_the_level_gains(
    level: str, hours: Decimal | None, *, asked: bool
) -> None:
    """Level 6 gains nothing, so its hours are not asked."""
    assert ("notice_training_unknown" in _issues(level, hours)) is asked
