"""Forfeit only unpaid thirteenth ratei when the signed clause applies."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.extra_month.liquidation.rules import exit_notice
from italian_payroll_engine.extra_month.liquidation.services import (
    run_settlements,
    settlement_issues,
)
from italian_payroll_engine.extra_month.services import run_accrual
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.extra_month.liquidation.test_services import (
    _request,
)


@pytest.mark.parametrize(
    ("cause", "disciplinary", "count", "notice"),
    [
        (TerminationCause.DISMISSAL, True, 0, False),
        (TerminationCause.DISMISSAL, False, 1, False),
        (TerminationCause.DISMISSAL, None, 1, True),
        (TerminationCause.RESIGNATION, None, 1, False),
    ],
)
def test_termination_settlement_and_missing_fact(
    cause: TerminationCause, disciplinary: bool | None, count: int, *, notice: bool
) -> None:
    """Six earned ratei; use the signed rule, not the just-cause flag."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    request = replace(
        _request(),
        ccnl_id=ccnl.meta.ccnl_id,
        level_code="ASSISTENTE",
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            date(2026, 6, 30),
            ended_by=cause,
            disciplinary_dismissal=disciplinary,
        ),
    )
    items = run_settlements(request, ccnl)
    assert len(items) == count
    assert sum((a.fraction for a in items), Decimal(0)) == Decimal(count) / 2
    assert settlement_issues(request, ccnl, items) == ()
    assert len(exit_notice(request, ccnl)) == int(notice)
    assert exit_notice(replace(request, employment_period=None), ccnl) == ()
    assert exit_notice(replace(request, period_id=PeriodId(2026, 5)), ccnl) == ()


def test_unstated_reason_asks_for_the_fact_without_blocking() -> None:
    """The notice names the input to state and cites the forfeiture clause."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    clause = ccnl.parameters.thirteenth_disciplinary_exit
    assert clause is not None
    request = replace(
        _request(),
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), date(2026, 6, 30), ended_by=TerminationCause.DISMISSAL
        ),
    )
    (notice,) = exit_notice(request, ccnl)
    assert notice.blocks is False
    assert notice.capability == "base_salary"
    assert notice.fact == "disciplinary_dismissal"
    assert notice.source == clause.location
    assert "state EmploymentPeriod.disciplinary_dismissal" in notice.message


def test_plan_keeps_fourteenth_and_unconfigured_dismissal() -> None:
    """The signed switch neither takes the fourteenth nor applies to other CCNLs."""
    ccnl = load_ccnl("commercio-confcommercio")
    school = load_ccnl("istruzione-ricerca-aran")
    request = _request()
    plan_items = run_settlements(request, ccnl)
    period = EmploymentPeriod(
        date(2026, 1, 1),
        date(2026, 6, 30),
        ended_by=TerminationCause.DISMISSAL,
        disciplinary_dismissal=True,
    )
    planned = replace(
        request, employment_period=period, extra_month_settlements=plan_items
    )
    assert run_settlements(planned, ccnl) == plan_items
    assert (
        run_settlements(replace(planned, employment_period=None), school) == plan_items
    )
    prior = replace(planned, period_id=PeriodId(2026, 5))
    assert run_settlements(prior, school) == plan_items
    assert exit_notice(planned, ccnl) == ()
    assert [(a.kind.value, a.fraction) for a in run_settlements(planned, school)] == [
        ("fourteenth", Decimal("0.5"))
    ]


@pytest.mark.parametrize(("day", "expected"), [(23, 1), (24, 0), (25, 0)])
def test_thirteenth_does_not_recover_a_payment_before_exit(
    day: int, expected: int
) -> None:
    """The same ratei remain payable the day before exit, not on/after it."""
    school = load_ccnl("istruzione-ricerca-aran")
    request = replace(
        _request(),
        run=PayrollRun.thirteenth(2026, 12),
        period_id=PeriodId(2026, 12),
        payment_date=date(2026, 12, day),
        ccnl_id=school.meta.ccnl_id,
        level_code="ASSISTENTE",
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            date(2026, 12, 24),
            ended_by=TerminationCause.DISMISSAL,
            disciplinary_dismissal=True,
        ),
    )
    accrual = run_accrual(request, school, date(2026, 12, 1))
    assert accrual is not None
    assert accrual.fraction == Decimal(expected)
