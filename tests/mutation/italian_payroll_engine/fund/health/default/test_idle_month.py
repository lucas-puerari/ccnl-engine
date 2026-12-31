"""A health fund in a month of a vertical part time not worked.

Fondo Est is owed for every month of the employment, those not worked
included (Fondo Est, FAQ "part time verticale"): Commercio level 4 owes
13.00 and 1.30 of solidarity in such a month.  The payslip has no pay to
withhold the worker's 2.00 from: it is not withheld, a notice says so, and
the closing state stays consistent.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine, PeriodResult
from italian_payroll_engine.fund.health.default.policies import IDLE_SHARE
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    commercio_l4,
    period,
    year,
)

_ENGINE = PayrollEngine.bundled()


def _fund(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is account and "fondo_est" in e.entry_id
        ),
        Decimal(0),
    )


def _idle_month(result: PeriodResult) -> None:
    """Check the employer's share is owed and the worker's not withheld, said so."""
    assert result.period_gross == 0
    assert _fund(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal("13.00")
    assert _fund(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    assert IDLE_SHARE in {i.code for i in result.issues}


def test_a_first_month_not_worked_is_computed() -> None:
    """January not worked, the first run of the employment."""
    worker = replace(
        commercio_l4(), work_pattern=WorkPattern(months=frozenset(range(2, 13)))
    )
    _idle_month(_ENGINE.calculate_period(period(worker, 1)))


@pytest.mark.parametrize(
    "ended_on", [None, date(2026, 4, 30)], ids=["open", "ending-in-april"]
)
def test_february_not_worked_in_a_year(ended_on: date | None) -> None:
    """February not worked, the employment open or ending in April."""
    end = (
        None
        if ended_on is None
        else EmploymentPeriod(
            HIRED,
            ended_on,
            ended_by=TerminationCause.RESIGNATION,
            just_cause=False,
            naspi_case=NaspiCase.ORDINARY,
        )
    )
    worker = replace(
        commercio_l4(end),
        work_pattern=WorkPattern(months=frozenset(range(1, 13)) - {2}),
    )
    changes = (
        ()
        if ended_on is None
        else (
            EmploymentChange(date(2026, 3, 1), weekly_hours=WeeklyHours(Decimal(20))),
        )
    )
    runs = _ENGINE.calculate_competence_year(
        year(worker, changes=changes)
    ).period_results
    (february,) = (
        r for r in runs if r.run is not None and r.run.run_id == "2026-02-regular"
    )
    _idle_month(february)
    worked = next(
        r for r in runs if r.run is not None and r.run.run_id == "2026-03-regular"
    )
    assert _fund(worked, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal("2.00")
    assert IDLE_SHARE not in {i.code for i in worked.issues}
