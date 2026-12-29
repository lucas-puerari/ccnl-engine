"""Contexts and events of a worker whose premium goes by category."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import NoPensionFund
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["LATERIZI", "SUNDAY", "TERME", "WEEKDAY", "context"]

TERME, LATERIZI = "aziende-termali-federterme", "laterizi-industria-f021"
SUNDAY, WEEKDAY = date(2026, 3, 15), date(2026, 3, 10)


def context(
    ccnl: str,
    level: str,
    *events: WorkEvent,
    category: WorkerCategory | None = None,
    roles: frozenset[str] | None = frozenset(),
) -> RunContext:
    """Return the context of the run of March 2026, the seniority not stated.

    Returns:
        The context the engine builds for the request.
    """
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl,
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(10)),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=3, year=2026),
        category=category,
        roles=roles,
        events=events,
    )
    return build_context(request, bundled_repository(), bundled_policies())
