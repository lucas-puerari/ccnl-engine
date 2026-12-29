"""Notice of earlier reduced-pay absences a standalone run cannot observe."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def reduced_pay_issue(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> CalculationIssue | None:
    """Ask for prior lost ratei only when the paying run cannot see history.

    Returns:
        A nonblocking notice; the known days still pay at their known share.
    """
    clause = ccnl.parameters.thirteenth_reduced_pay
    run = request.run
    period = request.employment_period
    if clause is None or not clause.enabled or run is None or period is None:
        return None
    if run.run_kind is not RunKind.THIRTEENTH or request.plan_accrual_days is not None:
        return None
    if request.thirteenth_reduced_ratei is not None:
        return None
    if period.started_on >= date(run.year, run.month, 1):
        return None
    return CalculationIssue(
        code="thirteenth_reduced_pay_history_unknown",
        capability="base_salary",
        message=(
            "Earlier reduced-pay absence history is not stated: pass "
            "PeriodFacts.thirteenth_reduced_ratei for ratei lost in months "
            "not visible to this run; known days have been counted."
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        source=clause.provenance.location,
        blocks=False,
    )
