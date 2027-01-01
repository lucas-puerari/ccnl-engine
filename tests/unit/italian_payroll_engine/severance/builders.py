"""The real context of a run that settles the TFR, for the severance tests."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["settlement_context"]


def settlement_context(
    *,
    month: int = 1,
    ccnl_id: str = "turismo-federalberghi",
    level: str = "4",
    period: EmploymentPeriod | None = None,
    **changes: object,
) -> RunContext:
    """Return the context of the run of ``month`` 2026, with request ``changes``.

    Returns:
        The context of a Turismo level 4 worker, by default employed from 1
        January 2020 to 31 January 2026, paid on the 27th.
    """
    fields: dict[str, object] = {
        "period_id": PeriodId(year=2026, month=month),
        "payment_date": date(2026, month, 27),
        "ccnl_id": ccnl_id,
        "level_code": level,
        "employer": EmployerProfile(headcount=Headcount(10)),
        "seniority": new_hire(),
        "tfr_treasury_fund": False,
        "pension_fund": NoPensionFund(),
        "run": PayrollRun(run_kind=RunKind.REGULAR, month=month, year=2026),
        "employment_period": period
        or EmploymentPeriod(date(2020, 1, 1), date(2026, month, 28)),
    }
    fields.update(changes)
    request = PeriodCalculationRequest(**fields)  # type: ignore[arg-type]
    return build_context(request, bundled_repository(), bundled_policies())
