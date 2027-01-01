"""The extra-month decision explains a working-day qualification rule."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.compensation.models import AccrualComparison
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import run_schedule
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.withholding.builders import (
    calendar_schedule,
)


def test_june_working_days_are_explained_on_the_thirteenth_decision() -> None:
    """The caller's 15-working-day rule excludes 16-30 June 2026.

    Those 15 calendar days have two Sundays, hence only 13 working days.
    July through December supply six of the twelve ratei, or half a month.
    """
    accrual = ExtraMonthAccrual.of(
        run_schedule(ExtraMonthKind.THIRTEENTH, 12, Decimal(1)),
        2026,
        EmploymentPeriod(date(2026, 6, 16)),
        rule=MonthAccrualRule(
            min_days=15,
            comparison=AccrualComparison.AT_LEAST,
            working_days=True,
        ),
    )
    calendar = WorkCalendar.from_additional_months(2026, 14)
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=12),
            payment_date=date(2026, 12, 18),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            run=PayrollRun.thirteenth(2026, 12),
            extra_month_accrual=accrual,
            withholding_schedule=calendar_schedule(calendar),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = (
        d for d in result.decisions if d.reason_code == "extra_month_ratei_counted"
    )
    assert decision.inputs["months"] == "6"
    assert decision.inputs["fraction"] == Decimal("0.5")
    assert decision.inputs["working_days"] == "true"
