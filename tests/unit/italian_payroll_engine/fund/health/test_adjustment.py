"""Direct checks for fixed dues and rates in contractual fund adjustments."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.fund.health.enrolment.models import EnrolmentFee
from italian_payroll_engine.fund.health.fixed_term.models import FixedTermOptIn
from italian_payroll_engine.fund.health.models import FundAmount
from italian_payroll_engine.fund.health.services import (
    _monthly,
    _paid,
    _paid_shares,
    _post,
    _regular_run_closed,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    PeriodState,
    WeeklyHours,
)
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


@pytest.mark.parametrize(
    ("hours", "employer", "employee"),
    [(20, 6, 1), (21, 10, 2)],
    ids=["at-reduced-limit", "above-reduced-limit"],
)
def test_reduced_shares_apply_up_to_the_weekly_hours_limit(
    hours: int, employer: int, employee: int
) -> None:
    """The clause takes €6 and €1 up to 20 hours, otherwise €10 and €2."""
    fund = BASE.model_copy(
        update={
            "reduced_employer": FundAmount(monthly=_series("6")),
            "reduced_employee": FundAmount(monthly=_series("1")),
            "reduced_up_to_weekly_hours": Decimal(20),
        }
    )
    ctx = _context((fund,), weekly_hours=WeeklyHours(Decimal(hours)))
    assert _paid_shares(ctx, fund, fixed=True) == (Decimal(employer), Decimal(employee))


def test_enrolment_fee_adds_to_the_employer_share() -> None:
    """The June hire's €5 one-off fee makes the employer owe €10 + €5."""
    fund = BASE.model_copy(
        update={"enrolment_fee": EnrolmentFee(employer=_series("5"))}
    )
    ctx = _context((fund,), employment_period=EmploymentPeriod(date(2026, 6, 1)))
    assert _paid_shares(ctx, fund, fixed=True) == (Decimal(15), Decimal(2))


def test_nondeductible_worker_share_only_moves_the_cassa_edile_inps_base() -> None:
    """With no solidarity, retain both shares; INPS moves by 15% of €12 less €2."""
    fund = BASE.model_copy(
        update={
            "inps_base_share": Decimal("0.15"),
            "employee_deductible": False,
            "solidarity_rate": Decimal(0),
        }
    )
    part = _paid(_context((fund,)), fund, fixed=True)
    assert [i.amount for i in part.items] == [Decimal(10), Decimal(2)]
    assert (part.inps_base, part.irpef_base) == (Decimal("-0.20"), Decimal(0))


@pytest.mark.parametrize(
    ("alternative", "due"),
    [(False, "21.20"), (True, "16.96")],
    ids=["share-includes-ratei", "element-excludes-ratei"],
)
def test_rate_of_minimum_reads_settled_ratei_only_for_shares(
    alternative: bool, due: str
) -> None:
    """One percent of €1,695.69, with another 3/12 of the base for shares."""
    fund = BASE.model_copy(
        update={
            "employer": FundAmount(rate=_series("0.01")),
            "alternative": FundAmount(rate=_series("0.01")),
            "extra_months": True,
        }
    )
    start, end = date(2026, 4, 1), date(2026, 6, 30)
    settlement = ExtraMonthAccrual(
        kind=ExtraMonthKind.THIRTEENTH,
        window=AccrualWindow(date(2026, 1, 1), start, date(2026, 12, 31)),
        months=3,
        ended_on=end,
    )
    ctx = _context(
        (fund,),
        employment_period=EmploymentPeriod(start, ended_on=end),
        settlements=(settlement,),
    )
    amount = fund.alternative if alternative else fund.employer
    assert _monthly(ctx, fund, amount) == Decimal(due)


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
