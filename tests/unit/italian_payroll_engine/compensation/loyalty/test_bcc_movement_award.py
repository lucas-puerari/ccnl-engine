"""Art. 102: EUR 1,800 salary + EUR 200 increments = EUR 2,000.

At the 25-year movement milestone, 0.9066 x 2,000 = EUR 1,813.20;
24 years or an ineligible professional-area level pays EUR 0. The monthly
chain is only an approximation of the enumerated Art. 102 pay components.
"""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.loyalty.rules import loyalty_premium
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

from .test_rules import _context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_movement_milestone_only_in_qualifying_month_and_levels() -> None:
    """EUR 2,000 x 90.66% = EUR 1,813.20 in April, zero at 24 years."""
    ctx = cast("SimpleNamespace", _context(start=date(2010, 7, 15)))
    ctx.contract.ccnl.parameters.loyalty_premium = SimpleNamespace(
        service_years=25,
        months=Decimal("0.9066"),
        recurrence="once",
        categories=(WorkerCategory.QUADRO,),
        subsectors=(),
        in_service_on=None,
        manual_monthly_pay=False,
        levels=("QD3", "QD4"),
        service_basis="recognised",
        early_hours={},
        dismissal_pro_rata=False,
        manual_hours=None,
        base_allowances=None,
        provenance=SimpleNamespace(location=SimpleNamespace(section="Art. 102")),
    )
    ctx.request.level_code = "QD3"
    ctx.worker_category = WorkerCategory.QUADRO
    ctx.request.seniority = SeniorityFact.since(
        date(2001, 4, 15), SenioritySource.PAYSLIP
    )
    assert loyalty_premium(cast("RunContext", ctx)).amount == Decimal("1813.20")
    ctx.request.level_code = "3AP3"
    ctx.worker_category = WorkerCategory.IMPIEGATO
    assert loyalty_premium(cast("RunContext", ctx)).amount == 0
    ctx.request.level_code = "QD3"
    ctx.worker_category = WorkerCategory.QUADRO
    ctx.request.seniority = SeniorityFact.since(
        date(2002, 4, 15), SenioritySource.PAYSLIP
    )
    assert loyalty_premium(cast("RunContext", ctx)).amount == 0
    ctx.request.seniority = SeniorityFact.since(
        date(2001, 4, 15), SenioritySource.PAYSLIP
    )
    ctx.request.period_id.month = 5
    assert loyalty_premium(cast("RunContext", ctx)).amount == 0


@pytest.mark.parametrize(
    "case", ["missing", "annual", "recent", "ended_prior", "ended_early", "ended_late"]
)
def test_recognised_service_requires_active_milestone(case: str) -> None:
    """EUR 2,000 x 90.66% pays EUR 1,813.20 only while employed."""
    ctx = cast("SimpleNamespace", _context(start=date(2010, 7, 15)))
    ctx.contract.ccnl.parameters.loyalty_premium = SimpleNamespace(
        service_years=25,
        months=Decimal("0.9066"),
        recurrence="annual" if case == "annual" else "once",
        categories=(WorkerCategory.QUADRO,),
        subsectors=(),
        in_service_on=None,
        manual_monthly_pay=False,
        levels=("QD3",),
        service_basis="recognised",
        early_hours={},
        dismissal_pro_rata=False,
        manual_hours=None,
        base_allowances=None,
        provenance=SimpleNamespace(location=SimpleNamespace(section="Art. 102")),
    )
    ctx.request.level_code = "QD3"
    ctx.worker_category = WorkerCategory.QUADRO
    ctx.request.seniority = (
        None
        if case == "missing"
        else SeniorityFact.since(
            date(2026, 4, 15) if case == "recent" else date(2001, 4, 15),
            SenioritySource.PAYSLIP,
        )
    )
    if case in {"ended_prior", "ended_early", "ended_late"}:
        ctx.request.employment_period = EmploymentPeriod(
            started_on=date(2010, 7, 15),
            ended_on={
                "ended_prior": date(2026, 3, 31),
                "ended_early": date(2026, 4, 14),
                "ended_late": date(2026, 4, 20),
            }[case],
        )
    expected = Decimal("1813.20") if case == "ended_late" else Decimal(0)
    assert loyalty_premium(cast("RunContext", ctx)).amount == expected


def test_annual_award_requires_employment_through_anniversary() -> None:
    """Employment ending April 14 cannot earn the April 15 EUR 2,000 award."""
    ctx = cast("SimpleNamespace", _context())
    ctx.request.employment_period = EmploymentPeriod(
        started_on=date(2006, 4, 15), ended_on=date(2026, 4, 14)
    )
    assert loyalty_premium(cast("RunContext", ctx)).amount == 0
