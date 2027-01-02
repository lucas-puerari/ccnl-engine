"""Direct checks of annual award day bounds, due dates and postings."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.compensation.attendance.models import AttendanceAward
from italian_payroll_engine.compensation.attendance.services import (
    _clause_due,
    attendance_award,
    attendance_issue,
)
from italian_payroll_engine.inputs import AnnualAttendance, EmploymentPeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_AGREEMENT = "sanita-privata-aiop-aris"
_TARGET = AnnualAttendance(worked_days=256, protected_days=2)


def _context(
    month: int = 7,
    agreement: str = _AGREEMENT,
    attendance: AnnualAttendance | None = None,
    *,
    thirteenth: bool = False,
) -> RunContext:
    """Build the context without running payroll.

    Returns:
        The run context containing the resolved rule and stated facts.
    """
    year = 2026
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=year, month=month),
        payment_date=date(year, month, 27),
        ccnl_id=agreement,
        level_code="D" if agreement == _AGREEMENT else "IV",
        employment_period=EmploymentPeriod(date(2020, 7, 1)),
        roles=frozenset(),
        annual_attendance=attendance,
        run=PayrollRun.thirteenth(year, month) if thirteenth else None,
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_award_due_only_on_a_month_pay_run_in_the_effective_period() -> None:
    """No clause, different month, pre-effect and extra-month runs do not pay it."""
    july = _context()
    terms = replace(july.contract.tctx, competence=date(2020, 7, 31))
    earlier = replace(july, contract=replace(july.contract, tctx=terms))
    for ctx in (
        _context(agreement="terziario-confesercenti"),
        _context(month=6),
        earlier,
        _context(thirteenth=True),
    ):
        assert _clause_due(ctx) is None
        assert not attendance_issue(ctx)
        assert not attendance_award(ctx).items
    assert _clause_due(_context()) is not None


def test_target_is_taxable_and_missing_differs_from_zero() -> None:
    """A 256+2 day year earns 450; zero days are certified, not missing."""
    missing = _context()
    known_zero = _context(attendance=AnnualAttendance(worked_days=0, protected_days=0))
    (issue,) = attendance_issue(missing)
    assert issue.fact == "annual_attendance"
    assert not attendance_award(missing).items
    assert not attendance_issue(known_zero)
    assert not attendance_award(known_zero).items
    paid = attendance_award(_context(attendance=_TARGET))
    assert paid.amount == Decimal(450)
    assert paid.taxed == (True, True, True)
    assert paid.entries[0].amount == paid.items[0].amount == Decimal(450)


def test_counts_and_tariff_bounds_cannot_contradict_each_other() -> None:
    """Certified counts are disjoint, and the maximum cannot precede target days."""
    with pytest.raises(ValidationError, match="cannot exceed 366"):
        AnnualAttendance(worked_days=365, protected_days=2)
    clause = _clause_due(_context())
    assert clause is not None
    with pytest.raises(ValidationError, match="cannot be below"):
        AttendanceAward.model_validate({**clause.model_dump(), "maximum_days": 257})
    assert clause.amount(
        AnnualAttendance(worked_days=268, protected_days=0)
    ) == Decimal(585)
