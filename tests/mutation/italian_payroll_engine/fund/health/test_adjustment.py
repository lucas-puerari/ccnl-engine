"""Direct checks for fixed dues and rates in contractual fund adjustments."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.fund.health.fixed_term.models import FixedTermOptIn
from italian_payroll_engine.fund.health.models import FundAmount
from italian_payroll_engine.fund.health.services import (
    _monthly,
    _paid,
    _paid_shares,
    _post,
    _regular_run_closed,
)
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, PeriodState
from italian_payroll_engine.run.models import PayrollRun

from .test_complete_postings import BASE, _context, _series

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _after_regular(ctx: RunContext, month: int = 6) -> RunContext:
    """Close a regular run in the opening history.

    Returns:
        The updated context.
    """
    opening = PeriodState.zero()
    run = PayrollRun.regular(2026, month)
    closed = replace(opening, accrual=opening.accrual.after(run.identifier))
    return replace(ctx, request=replace(ctx.request, opening_state=closed))


def test_regular_run_closed() -> None:
    """Only a regular run of the same competence month suppresses fixed dues."""
    regular = _context()
    adjustment = _context(run=PayrollRun.adjustment(2026, 6))
    assert not _regular_run_closed(regular)
    assert not _regular_run_closed(adjustment)
    assert not _regular_run_closed(_after_regular(adjustment, month=5))
    assert _regular_run_closed(_after_regular(adjustment))


def test_adjustment_alternative_is_only_paid_without_a_regular_run() -> None:
    """An employer not paying the fund owes the €16 element only once."""
    fund = BASE.model_copy(update={"alternative_scaled": False})
    ctx = _context((fund,), run=PayrollRun.adjustment(2026, 6))
    assert _post(ctx, (fund,), frozenset()).elements == Decimal(16)
    outcome = _post(_after_regular(ctx), (fund,), frozenset())
    assert not outcome.settlement.items
    assert not outcome.settlement.entries
    assert outcome.elements == Decimal(0)


def test_monthly_fixed_amounts_can_be_excluded_together() -> None:
    """A monthly €2 and annual €12/12 both disappear in rate-only mode."""
    ctx = _context()
    mixed = FundAmount(monthly=_series("2"), annual=_series("12"))
    assert _monthly(ctx, BASE, mixed) == Decimal(3)
    assert _monthly(ctx, BASE, mixed, include_fixed=False) == Decimal(0)
    assert _monthly(ctx, BASE, None) == Decimal(0)


def test_paid_shares_use_only_new_pay_in_rate_only_mode() -> None:
    """A 2% employer and 1% worker rate survive on €100 of INPS pay."""
    fund = BASE.model_copy(
        update={
            "rate_base": "inps_pay",
            "employer": FundAmount(
                monthly=_series("10"), annual=_series("12"), rate=_series("0.02")
            ),
            "employee": FundAmount(monthly=_series("2"), rate=_series("0.01")),
        }
    )
    ctx = replace(_context((fund,)), inps_pay=Decimal(100))
    assert _paid_shares(ctx, fund, fixed=True) == (Decimal(13), Decimal(3))
    assert _paid_shares(ctx, fund, fixed=False) == (Decimal(2), Decimal(1))
    part = _paid(ctx, fund, fixed=False)
    assert [i.amount for i in part.items] == [Decimal(2), Decimal("0.20"), Decimal(1)]
    assert part.irpef_base == Decimal(-1)


def test_fixed_term_catch_up_does_not_repeat() -> None:
    """The worker pays €2 plus six months at €12 only with the fixed dues."""
    clauses = FixedTermOptIn(
        initial_months_over=3, idle_months_charged=True, provenance=BASE.provenance
    )
    fund = BASE.model_copy(update={"fixed_term_opt_in": clauses})
    ctx = _context((fund,))
    period = EmploymentPeriod(date(2026, 1, 1), ended_on=date(2026, 6, 30))
    ctx = replace(
        ctx,
        request=replace(
            ctx.request, employment_period=period, contract_type=FixedTerm()
        ),
    )
    assert _paid_shares(ctx, fund, fixed=True) == (Decimal(10), Decimal(74))
    assert _paid_shares(ctx, fund, fixed=False) == (Decimal(0), Decimal(0))


def test_idle_month_has_no_employee_share() -> None:
    """The employer still owes the fund when there is no pay to withhold from."""
    ctx = _context()
    idle = replace(ctx, proration=replace(ctx.proration, idle=True))
    assert _paid_shares(idle, BASE, fixed=True) == (Decimal(10), Decimal(0))


def test_welfare_only_posts_the_due_amount() -> None:
    """A €120 annual benefit posts €10 per month but no empty repeat."""
    fund = BASE.model_copy(
        update={
            "employer": FundAmount(annual=_series("120")),
            "employee": None,
            "welfare": True,
        }
    )
    ctx = _context((fund,), run=PayrollRun.adjustment(2026, 6))
    original = _post(ctx, (fund,), frozenset({fund.code}))
    assert [i.amount for i in original.settlement.items] == [Decimal(10)]
    repeated = _post(_after_regular(ctx), (fund,), frozenset({fund.code}))
    assert not repeated.settlement.items
    assert not repeated.settlement.entries
    variable = fund.model_copy(
        update={
            "employer": FundAmount(rate=_series("0.10")),
            "rate_base": "inps_pay",
        }
    )
    paid = _paid(replace(ctx, inps_pay=Decimal(100)), variable, fixed=False)
    assert [i.amount for i in paid.items] == [Decimal(10)]
