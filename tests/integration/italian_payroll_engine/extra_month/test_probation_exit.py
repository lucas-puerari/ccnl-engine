"""Direct cases for the additional-month probation exit rule."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.extra_month.decision.services import (
    probation_exit_decisions,
)
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

_ID = "metalmeccanico-artigianato"
_HIRE = date(2026, 3, 1)
_END = date(2026, 3, 31)
_OFFICE = WorkerCategory.IMPIEGATO
_INSIDE = EmploymentPeriod(_HIRE, _END, probation_until=_END)


def _request() -> PeriodCalculationRequest:
    """Build the office worker's final payroll input.

    Returns:
        The March regular run request.
    """
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=_END,
        ccnl_id=_ID,
        level_code="4",
        run=PayrollRun.regular(2026, 3),
        category=_OFFICE,
        employment_period=_INSIDE,
    )


@pytest.mark.parametrize("day", [20, 30], ids=["before-payment", "after-payment"])
def test_construction_exclusion_only_changes_the_final_settlement(day: int) -> None:
    """The ordinary run is unchanged and the exit never adds a fourteenth."""
    end = date(2026, 6, day)
    request = replace(
        _request(),
        ccnl_id="edilizia-artigianato-cna",
        level_code="5",
        period_id=PeriodId(year=2026, month=6),
        run=PayrollRun.fourteenth(2026, 6),
        payment_date=date(2026, 6, 28),
        employment_period=EmploymentPeriod(date(2026, 4, 1), end, probation_until=end),
    )
    paid = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    assert paid.period_gross == Decimal("544.82")
    final = replace(
        request,
        run=PayrollRun.regular(2026, 6),
        payment_date=end,
        opening_state=(
            paid.closing_state if request.payment_date < end else request.opening_state
        ),
    )
    ccnl = load_ccnl(request.ccnl_id)
    assert [a.kind for a in run_settlements(final, ccnl)] == [ExtraMonthKind.THIRTEENTH]
    decisions = probation_exit_decisions(final, ccnl)
    if request.payment_date < end:
        assert decisions == ()
    else:
        (denial,) = decisions
        assert denial.inputs["kind"] == "fourteenth"
        assert denial.inputs["scope"] == "termination_settlement"
        assert denial.amount == 0
        assert denial.source is not None
