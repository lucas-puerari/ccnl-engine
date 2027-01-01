"""A yearly fund's scheduled charge depends on the run and service dates."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.fund.health.yearly.rules import (
    partial_year_paths,
    yearly_share,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _context(
    slug: str, level: str, run: PayrollRun, period: EmploymentPeriod | None
) -> RunContext:
    """Build the real run of the worker whose fund is under test.

    Returns:
        The resolved run context without calculating a payslip.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(run.year, run.month),
        run=run,
        payment_date=date(run.year, run.month, 27),
        ccnl_id=slug,
        level_code=level,
        employment_period=period,
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(
    ("run", "share"),
    [(PayrollRun.regular(2026, 12), 0), (PayrollRun.thirteenth(2026, 12), 1)],
)
def test_prosolidar_is_charged_on_the_december_thirteenth(
    run: PayrollRun, share: int
) -> None:
    """ABI art. 22 collects the whole annual share on the extra run, not twice."""
    ctx = _context("bancari-abi", "3A1", run, EmploymentPeriod(date(2025, 1, 1)))
    fund = next(
        f for f in ctx.contract.ccnl.parameters.health_funds if f.code == "prosolidar"
    )

    assert yearly_share(fund, ctx) == Decimal(share)


@pytest.mark.parametrize(
    ("hired", "share"),
    [(date(2025, 12, 31), 1), (date(2026, 1, 1), 1), (date(2026, 1, 2), 0)],
)
def test_tessile_moda_reserves_the_annual_charge_for_staff_on_january_first(
    hired: date, share: int
) -> None:
    """Service on 1 January is sufficient, but a hire one day later does not pay."""
    ctx = _context(
        "tessile-smi", "3", PayrollRun.regular(2026, 1), EmploymentPeriod(hired)
    )
    fund = next(
        f
        for f in ctx.contract.ccnl.parameters.health_funds
        if f.code == "ente_bilaterale_moda"
    )

    assert yearly_share(fund, ctx) == Decimal(share)


@pytest.mark.parametrize(
    ("cause", "unresolved"),
    [
        (TerminationCause.DISMISSAL, False),
        (TerminationCause.RESIGNATION, True),
        (None, False),
    ],
)
def test_fia_partial_year_limitation_distinguishes_dismissal_from_other_ends(
    cause: TerminationCause | None, *, unresolved: bool
) -> None:
    """FIA settles dismissals; for a resignation it leaves the balance open."""
    ctx = _context(
        "impiegati-tecnici-agricoli",
        "3",
        PayrollRun.regular(2026, 4),
        EmploymentPeriod(
            date(2025, 1, 1),
            None if cause is None else date(2026, 4, 20),
            ended_by=cause,
        ),
    )

    assert partial_year_paths(ctx) == (
        {"impiegati-tecnici-agricoli/health_fund_partial_year"} if unresolved else set()
    )


def test_a_monthly_fund_does_not_flag_partial_year_service() -> None:
    """A monthly fund does not get the annual limitation for a new hire."""
    ctx = _context(
        "commercio-confcommercio",
        "4",
        PayrollRun.regular(2026, 3),
        EmploymentPeriod(date(2026, 3, 10)),
    )

    assert partial_year_paths(ctx) == frozenset()


def test_unknown_employment_dates_do_not_assert_a_partial_year() -> None:
    """Without a period the annual schedule is used, not flagged as a partial year."""
    ctx = _context("bancari-abi", "3A1", PayrollRun.regular(2026, 12), None)

    assert partial_year_paths(ctx) == frozenset()
