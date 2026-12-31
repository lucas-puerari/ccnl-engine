"""Lapidei arts. 78 and 89, retained by the later renewals."""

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
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.termination.builders import decision

pytestmark = pytest.mark.census("lapidei-industria")


@pytest.mark.parametrize(
    ("manual", "first", "pays"),
    [(True, "2026-03-11", Decimal(40) / 174), (False, "2026-03-15", Decimal(1))],
)
def test_notice_uses_the_legal_qualification(
    *, manual: bool, first: str, pays: Decimal
) -> None:
    """Manual: one 40h week; intermediate B: 72 - 24/2 = 60 months."""
    act = date(2026, 3, 10)
    hired = date(2020, 3, 10)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=Employment(
                ccnl_id="lapidei-industria",
                level_code="B",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO if manual else WorkerCategory.IMPIEGATO,
                employment_period=EmploymentPeriod(
                    hired, act, TerminationCause.DISMISSAL, False
                ),
                seniority=SeniorityFact(
                    72, act, SenioritySource.EMPLOYER_RECORDS, operaio_months=24
                ),
                full_time_week_days=5,
                work_pattern=WorkPattern(
                    weekday_hours=tuple(map(Decimal, (8, 8, 8, 8, 8, 0, 0)))
                ),
                roles=frozenset() if manual else frozenset({"intermedio"}),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(act),)),
        )
    )
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == first
    assert due.inputs["indemnity_months"] == pays
