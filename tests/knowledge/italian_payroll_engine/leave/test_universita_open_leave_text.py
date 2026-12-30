"""University rest and leave, signed 2008 p. 23 and 2024 pp. 119, 131.

Four abolished-holiday days at 36/5 hours a day give 28.8 hours a year.
A two-hour unrecovered permit costs twice the stated hourly wage.
The employer-selected voucher is stated at its local amount by the caller.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    LeaveTakenEvent,
    SicknessEpisode,
    WelfareEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("universita-aran")


def _run(*events: WorkEvent) -> PeriodResult:
    hired = date(2020, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="universita-aran",
                level_code="COLLABORATORE",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
        )
    )


def test_four_suppressed_holiday_days_are_paid_and_credited() -> None:
    """2008 art. 28(6), p. 23; 2024 art. 95(6), p. 111: 4 * 36/5 / 12 = 2.4 hours."""
    ordinary = _run()
    taken = _run(
        LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.EX_FESTIVITA, Decimal(1))
    )
    balance = ordinary.closing_state.accrual.leave.balance(
        LeaveBucket.EX_FESTIVITA, 2026
    )
    assert balance.accrued == Decimal("2.4")
    assert taken.period_gross == ordinary.period_gross


def test_unrecovered_two_hours_reduce_pay_by_the_hourly_wage() -> None:
    """2024 art. 100(3), p. 119: 2 hours * caller's 15 EUR/hour = 30 EUR."""
    result = _run(
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(2),
            hourly_rate=Decimal(15),
            suspends_accrual=False,
            no_pay_due=False,
        )
    )
    assert result.unpaid_absence_deduction == Decimal(30)


def test_daily_medical_visit_loses_accessory_pay() -> None:
    """2024 art. 101(6), p. 120: a daily visit loses accessory pay.

    Full virtual pay of 2,132.25 x .80 x .025 gives 42.65 in both runs.
    Law 112/2008 art. 71: 182.26 / 30 = 6.08 EUR. The daily
    medical absence shares the sickness regime, unlike the hourly permit.
    """
    ordinary = _run()
    medical_day = _run(
        SicknessEpisode("medical-visit", date(2026, 3, 10), date(2026, 3, 10))
    )
    assert ordinary.period_gross == Decimal("2089.60")
    assert medical_day.period_gross - medical_day.unpaid_absence_deduction == Decimal(
        "2083.52"
    )


def test_adopted_voucher_on_agile_day_is_a_caller_supplied_benefit() -> None:
    """2008 art. 60(2,7), p. 46: two eligible days at 7 EUR = 14 EUR.

    2026 art. 3, p. 3: agile days count ordinary scheduled hours.
    Eligibility and the chosen unit value are employer facts, not extra wages.
    """
    ordinary = _run()
    voucher = _run(WelfareEvent(date(2026, 3, 10), Decimal(14)))
    assert voucher.period_gross == ordinary.period_gross
    assert voucher.period_employer_cost - ordinary.period_employer_cost == Decimal(14)
