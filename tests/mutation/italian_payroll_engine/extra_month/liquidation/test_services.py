"""Termination ratei on a stand-alone final payslip."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.extra_month.liquidation.services import (
    run_settlements,
    settlement_issues,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

_CCNL = load_ccnl("commercio-confcommercio")


def _request() -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=6),
        payment_date=date(2026, 6, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        run=PayrollRun.regular(2026, 6),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 30)),
    )


def test_june_final_payslip_counts_only_worked_months_of_both_ratei() -> None:
    """Jan + June work: 2/12 thirteenth and 2/12 July-payable fourteenth.

    At June 30 the July 1 payment is after termination, so both accrued
    extra months settle on June's regular run, not a July extra run.
    """
    request = replace(_request(), work_pattern=WorkPattern(months=frozenset({1, 6})))
    accrued = run_settlements(request, _CCNL)
    assert {a.kind.value: a.accrued * a.scale for a in accrued} == {
        "thirteenth": Decimal(2),
        "fourteenth": Decimal(2),
    }


def test_only_an_earlier_regular_run_of_this_year_marks_absences_unknown() -> None:
    """Closing January leaves five earlier months unknown; a 2025 run does not."""
    request = _request()
    settlements = run_settlements(request, _CCNL)
    january = PayrollRun.regular(2026, 1).identifier
    old = PayrollRun.regular(2025, 1).identifier
    for closed, expected in (
        ((), ()),
        ((old,), ()),
        ((january,), ("termination_window_absences_unknown",)),
    ):
        state = PeriodState(accrual=EmploymentAccrualState(competence_runs=closed))
        issues = settlement_issues(
            replace(request, opening_state=state), _CCNL, settlements
        )
        assert tuple(issue.code for issue in issues) == expected
