"""Read the pay clauses of a CCNL for the worker of the run."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.fixed_term.rules import with_fixed_term_pay
from italian_payroll_engine.compensation.home_work.rules import with_home_work
from italian_payroll_engine.compensation.intermittent.rules import with_intermittent_pay
from italian_payroll_engine.compensation.service_percentage.rules import with_role_pay

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def with_worker_pay(
    ccnl: CCNL, request: PeriodCalculationRequest, category: WorkerCategory | None
) -> CCNL:
    """Return ``ccnl`` with the pay of the contract and the roles of the worker.

    Returns:
        The CCNL with the pay of a fixed term, then of the roles, then of an
        intermittent worker.
    """
    period_id, period = request.period_id, request.employment_period
    return with_intermittent_pay(
        with_role_pay(
            with_home_work(
                with_fixed_term_pay(ccnl, category, request.contract_type),
                request.roles,
            ),
            request.roles,
            request.level_code,
        ),
        request.roles,
        date(period_id.year, period_id.month, 1),
        request.employer.headcount.value,
        None if period is None else period.started_on,
    )
