"""Studi art. 13 ter pp. 5-6: 120 euro in August from 2027.

The 31 July service check excludes an unpaid, unindemnified leave on that
same day (the engine names this missing historical fact in the notice).
A fixed term hired 1 May has three months by 31 July; hired 2 May does not.
No cash amount enters gross, net or TFR: the notice is not a pay item.
The eligibility line at the end of page 5 is cut: OCR and page 6 complete
'anzianità di servizio, anche non consecutiva, di almeno 3 mesi'.
"""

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


def _notice(
    year: int,
    month: int,
    *,
    hired: date = date(2026, 1, 1),
    ended: date | None = None,
    probation: date | None = None,
    half: bool = False,
    fixed: bool = False,
) -> str | None:
    """Return the non-blocking platform credit notice, if eligible.

    Returns:
        The notice text, or None when not owed.
    """
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=load_ccnl("studi-professionali-confprofessioni")
            ),
            run_kind=RunKind.REGULAR,
            request=SimpleNamespace(
                period_id=PeriodId(year, month),
                employment_period=EmploymentPeriod(
                    hired, ended, probation_until=probation
                ),
                contract_type=FixedTerm() if fixed else None,
                weekly_hours=WeeklyHours(Decimal(20 if half else 40)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                events=(),
            ),
        ),
    )
    issue = welfare_issue(ctx)
    if issue is not None:
        assert not issue.blocks
        return issue.message
    return None


@pytest.mark.census("studi-professionali-confprofessioni")
def test_first_august_and_exclusions() -> None:
    """Before August 2027 no credit; August 2027 120, half-time 60 EUR."""
    assert _notice(2027, 7) is None
    assert _notice(2026, 8) is None
    assert "120.00 euro" in (_notice(2027, 8) or "")
    assert "60.00 euro" in (_notice(2027, 8, half=True) or "")
    assert _notice(2027, 8, hired=date(2027, 8, 1)) is None
    assert _notice(2027, 8, ended=date(2027, 7, 30)) is None
    assert _notice(2027, 8, probation=date(2027, 7, 31)) is None
    assert _notice(2027, 8, probation=date(2027, 7, 30)) is not None


@pytest.mark.census("studi-professionali-confprofessioni")
def test_fixed_term_and_leave_fact() -> None:
    """1 May to 31 July is three months; 2 May is one day short."""
    assert _notice(2027, 8, hired=date(2027, 5, 1), fixed=True) is not None
    assert _notice(2027, 8, hired=date(2027, 5, 2), fixed=True) is None
    assert "unpaid, unindemnified leave on 2027-07-31" in (_notice(2027, 8) or "")
