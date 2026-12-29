"""Boundaries of the optional 31 July welfare eligibility date."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.welfare.rules import welfare_issue
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WeeklyHours
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _eligible(
    month: int,
    start: date,
    *,
    end: date | None = None,
    probation: date | None = None,
    fixed: bool = False,
) -> bool:
    """Check the August notice for a worker on the eligibility date.

    Returns:
        Whether the run names the credit.
    """
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=load_ccnl("studi-professionali-confprofessioni")
            ),
            run_kind=RunKind.REGULAR,
            request=SimpleNamespace(
                period_id=PeriodId(2027, month),
                employment_period=EmploymentPeriod(
                    start, end, probation_until=probation
                ),
                contract_type=FixedTerm() if fixed else None,
                weekly_hours=WeeklyHours(Decimal(40)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                events=(),
            ),
        ),
    )
    return welfare_issue(ctx) is not None


@pytest.mark.parametrize(
    ("month", "start", "end", "probation", "fixed", "due"),
    [
        (7, date(2026, 1, 1), None, None, False, False),
        (8, date(2026, 1, 1), None, None, False, True),
        (8, date(2027, 7, 31), None, None, False, True),
        (8, date(2027, 8, 1), None, None, False, False),
        (8, date(2026, 1, 1), date(2027, 7, 31), None, False, True),
        (8, date(2026, 1, 1), date(2027, 7, 30), None, False, False),
        (8, date(2026, 1, 1), None, date(2027, 7, 31), False, False),
        (8, date(2026, 1, 1), None, date(2027, 7, 30), False, True),
        (8, date(2027, 5, 1), None, None, True, True),
        (8, date(2027, 5, 2), None, None, True, False),
    ],
)
def test_31_july_and_1_august_boundaries(
    month: int,
    start: date,
    end: date | None,
    probation: date | None,
    fixed: bool,
    due: bool,
) -> None:
    """The August run checks 31 July, not August 1 or January 1."""
    assert _eligible(month, start, end=end, probation=probation, fixed=fixed) is due
