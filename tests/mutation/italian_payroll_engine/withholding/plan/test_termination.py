"""Pin contractual payment-day boundaries and vertical-work slot projections."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.models import DEFAULT_MONTH_ACCRUAL_RULE
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.withholding.plan.services import (
    _slot_fraction,
    resolve_withholding_schedule,
    upcoming_recurring_gross,
)
from tests.integration.italian_payroll_engine.withholding.builders import (
    calendar_schedule,
)


def test_june_termination_excludes_july_payable_fourteenth() -> None:
    """June 30 is before July 1: no later fourteenth slot; July 1 keeps it."""
    run = PayrollRun.regular(2026, 6)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=6),
        payment_date=date(2026, 6, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        run=run,
        employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 6, 30)),
    )
    ccnl = load_ccnl("commercio-confcommercio")
    payment = PaymentId(run.identifier, request.payment_date)
    schedule = resolve_withholding_schedule(request, payment, ccnl, date(2026, 6, 1))
    assert [s.run for s in schedule.slots] == [
        run,
        *(PayrollRun.regular(2026, m) for m in range(1, 6)),
    ]
    assert all(s.run.run_kind.value != "fourteenth" for s in schedule.slots)
    assert all(s.payment.payment_date <= date(2026, 6, 30) for s in schedule.slots)
    july = replace(
        request, employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 7, 1))
    )
    boundary = resolve_withholding_schedule(july, payment, ccnl, date(2026, 6, 1))
    assert PayrollRun.fourteenth(2026, 6) in [s.run for s in boundary.slots]


def test_vertical_work_projects_only_worked_regular_and_extra_months() -> None:
    """January and June qualify: 2/12 of EUR 1000 is EUR 166.67.

    Regular pay-chain projections stay EUR 1000 per slot; the fraction
    helper distinguishes February's idle 0 from June's worked 1.
    """
    schedule = calendar_schedule(WorkCalendar.from_additional_months(2026, Decimal(13)))
    slots = tuple(s for s in schedule.slots if s.run.month in {1, 2, 6, 12})
    pattern = WorkPattern(months=frozenset({1, 6}))
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
    assert _slot_fraction(slots[1], None, DEFAULT_MONTH_ACCRUAL_RULE, pattern, {}) == 0
    assert _slot_fraction(slots[2], None, DEFAULT_MONTH_ACCRUAL_RULE, pattern, {}) == 1
    assert (
        _slot_fraction(slots[-1], None, DEFAULT_MONTH_ACCRUAL_RULE, pattern, {})
        == Decimal(2) / 12
    )
    assert upcoming_recurring_gross(chain, slots, pattern=pattern) == Decimal("4166.67")
