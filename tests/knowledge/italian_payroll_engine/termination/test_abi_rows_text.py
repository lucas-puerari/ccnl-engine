"""ABI signed coordinated text, arts. 36(8) and 88(3), pp. 90 and 218."""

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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    terminate,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_employer_apprentice_end_owes_one_month() -> None:
    """Art. 36(8): the end on 31 March opens 1 April to 30 April notice.

    One monthly instalment is owed instead of working it. The 3A1 full
    stipendio is EUR 2742.34 (annex 2), or EUR 2970.87 including 1/12
    of the thirteenth. Art. 36(1) sets the apprentice's last temporary
    allowance by net equivalence, so that gross cannot be derived from
    the one-month clause alone; the test checks the number of months.
    """
    result = terminate(
        Leaver(
            "bancari-abi",
            "3A1",
            date(2023, 4, 1),
            WorkerCategory.IMPIEGATO,
            apprentice_until(date(2026, 3, 31)),
        ),
        date(2026, 3, 10),
        ended=date(2026, 3, 31),
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-04-01"
    assert due.inputs["notice_last_day"] == "2026-04-30"
    assert due.inputs["indemnity_months"] == Decimal(1)


def test_certified_protected_resignation_pays_to_month_end() -> None:
    """Art. 88(3): on 10 March twenty conventional paydays remain.

    At EUR 2742.34 monthly 3A1, 20/30 is EUR 1828.23. The calendar
    month ends on the 31st, but the conventional wage month has 30 days.
    """
    start, end = date(2024, 1, 1), date(2026, 3, 10)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                roles=frozenset(),
                employment_period=EmploymentPeriod(
                    start,
                    end,
                    TerminationCause.RESIGNATION,
                    naspi_case=NaspiCase.PROTECTED_MATERNITY,
                ),
                seniority=SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(
                    NoticeIndemnityEvent(end, protected_resignation_certified=True),
                )
            ),
        )
    )
    assert [
        i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
    ] == [Decimal("1828.23")]
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_last_day"] == "2026-03-31"
