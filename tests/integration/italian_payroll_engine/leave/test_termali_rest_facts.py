"""The facts of a run the rests and the abolished festivities of Terme read.

Terme Federterme arts. 18 and 32 (CCNL of 8 October 2024, PDF pp. 33 and 44),
level 5 in March 2026, 22 working days, San Giuseppe on Thursday 19.  A whole
month is 64 / 12 = 5.3333 hours of rest and the 8 hours of the festivity.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.events import AbsenceEvent, LeaveBucket
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

_JANUARY = date(2026, 1, 1)
_HOURS = Decimal(8)


def _march(hired: date, *absences: AbsenceEvent) -> dict[LeaveBucket, tuple[str, bool]]:
    """Run March 2026 from an empty account.

    Returns:
        The hours of each bucket accrued, to four decimals, and if exact.
    """
    zero = fresh_tax_year(2026)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="5",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                full_time_week_days=5,
                pension_fund=NoPensionFund(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=absences),
            opening_state=replace(
                zero, accrual=replace(zero.accrual, leave=LeaveAccount())
            ),
        )
    )
    return {
        b.bucket: (str(b.accrued.quantize(Decimal("0.0001"))), b.exact)
        for b in result.closing_state.accrual.leave.balances
        if b.bucket in {LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA}
    }


@pytest.mark.parametrize(
    ("hired", "absences", "rests", "festivities"),
    [
        (_JANUARY, (), "5.3333", "8.0000"),
        (
            _JANUARY,
            (AbsenceEvent(date(2026, 3, 10), _HOURS, suspends_accrual=False),),
            "5.0909",
            "8.0000",
        ),
        (
            _JANUARY,
            (AbsenceEvent(date(2026, 3, 10), _HOURS, suspends_accrual=True),),
            "5.0909",
            "8.0000",
        ),
        (
            _JANUARY,
            (AbsenceEvent(date(2026, 3, 19), _HOURS, suspends_accrual=False),),
            "5.0909",
            "0.0000",
        ),
        (date(2026, 3, 19), (), "0.0000", "8.0000"),
        (date(2026, 3, 20), (), "0.0000", "0.0000"),
    ],
    ids=[
        "whole-month",
        "a-day",
        "a-day-suspended",
        "the-festivity",
        "hired-on-it",
        "hired-after-it",
    ],
)
def test_the_run_gives_the_rests_their_facts(
    hired: date, absences: tuple[AbsenceEvent, ...], rests: str, festivities: str
) -> None:
    """The share of the month absent, the employment and the day of the festivity."""
    assert _march(hired, *absences) == {
        LeaveBucket.ROL: (rests, True),
        LeaveBucket.EX_FESTIVITA: (festivities, True),
    }
