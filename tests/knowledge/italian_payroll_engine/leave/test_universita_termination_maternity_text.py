"""University leave and termination, 2024 arts. 95 and 109, pp. 112 and 131."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

pytestmark = pytest.mark.census("universita-aran")


def test_termination_settles_unspent_ferie() -> None:
    """2024 art. 95(15) and declaration 7, pp. 112-113: no automatic cashout.

    One unused day plus 28 / 12 days of March accrual would be worth
    (1 + 28 / 12) * 2,132.25 / 30 = EUR 236.92 using the derived
    by-30 absence-day divisor, but a dismissal alone does not certify
    that the impossibility of taking leave was beyond the worker's control.
    """
    result = run(
        3,
        ccnl="universita-aran",
        level="COLLABORATORE",
        category=WorkerCategory.IMPIEGATO,
        hired=date(2020, 1, 1),
        ended=date(2026, 3, 31),
        ended_by=TerminationCause.DISMISSAL,
        leave=(LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(12), Decimal(0)),),
        roles=frozenset(),
    )
    paid = [i.amount for i in result.pay_items if i.item_id.startswith("leave_ferie_")]
    assert paid == []
    assert any(
        i.code == "leave_cashout_eligibility_not_declared" for i in result.issues
    )


def test_vertical_part_time_maternity_includes_nonworking_days() -> None:
    """2024 art. 109(9-10), p. 131: 24/36 of 2,132.25 = 1,421.50 EUR.

    A March-wide maternity leave includes Thursdays and Fridays outside
    the three-day working week, without losing the monthly fixed pay.
    Both runs pay 1,421.50 - (1,421.50 * 80% * 2.5%) = 1,393.07.
    """
    hired = date(2020, 1, 1)
    pattern = WorkPattern(
        weekday_hours=(
            Decimal(8),
            Decimal(8),
            Decimal(8),
            Decimal(0),
            Decimal(0),
            Decimal(0),
            Decimal(0),
        )
    )

    def payroll(*events: MaternityLeaveEvent) -> Decimal:
        """Calculate a regular run with or without maternity leave.

        Returns:
            Paid gross after the statutory reduction and any absence deduction.
        """
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 3),
                payment_date=date(2026, 3, 27),
                employment=Employment(
                    ccnl_id="universita-aran",
                    level_code="COLLABORATORE",
                    category=WorkerCategory.IMPIEGATO,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(hired),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    roles=frozenset(),
                    work_pattern=pattern,
                    weekly_hours=WeeklyHours(Decimal(24)),
                    full_time_weekly_hours=WeeklyHours(Decimal(36)),
                ),
                employer=EMPLOYER,
                facts=PeriodFacts(events=events),
            )
        )
        return result.period_gross - result.unpaid_absence_deduction

    assert payroll() == Decimal("1393.07")
    assert payroll(MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31))) == Decimal(
        "1393.07"
    )
