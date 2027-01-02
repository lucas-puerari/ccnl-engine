"""Permanent-worker fixed amount of the solidarity fund and its eligibility.

D.I. 103594/2019 art. 9 c. 4: a fixed contribution of EUR 10 a month, for
twelve months, for each permanent worker not on probation; it is owed on the
monthly runs, not to fixed terms, and to an executive only when the fund
covers executives (the servizi ambientali fund does not).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.fund.solidarity.coverage.rules import (
    covered_fund,
    permanent_amount,
    solidarity_coverage_issue,
)
from italian_payroll_engine.inputs import FixedTerm, Permanent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId, RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.fund.solidarity.models import SolidarityFund
    from italian_payroll_engine.period.context.services import RunContext

_FUND = load_ccnl("igiene-ambientale-utilitalia").parameters.solidarity_fund
assert _FUND is not None
_WITHOUT_FIXED = _FUND.model_copy(update={"permanent_monthly": None})


def _ctx(
    *,
    fund: SolidarityFund | None = _FUND,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    contract: Permanent | FixedTerm | None = None,
    probation_until: date | None = None,
    run_kind: RunKind = RunKind.REGULAR,
) -> RunContext:
    """Build the context of a regular March 2026 run for a worker hired in 2025.

    Returns:
        The context with the given fund, category, contract and probation end.
    """
    request = SimpleNamespace(
        employer=SimpleNamespace(solidarity_fund_covered=True),
        contract_type=contract or Permanent(),
        employment_period=SimpleNamespace(probation_until=probation_until),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(parameters=SimpleNamespace(solidarity_fund=fund))
            ),
            request=request,
            run_kind=run_kind,
            worker_category=category,
            cp=SimpleNamespace(year=2026, month=3),
        ),
    )


def test_permanent_worker_out_of_probation_owes_ten_euro() -> None:
    """A permanent operaio whose probation ended in February pays EUR 10.00."""
    ctx = _ctx(probation_until=date(2026, 2, 28))
    assert permanent_amount(ctx) == Decimal("10.00")


def test_a_permanent_worker_without_a_probation_end_owes_ten_euro() -> None:
    """No probation recorded means out of the probation: EUR 10.00."""
    assert permanent_amount(_ctx()) == Decimal("10.00")


def test_a_permanent_worker_without_employment_dates_owes_ten_euro() -> None:
    """Without an employment period there is no recorded probation to exclude."""
    request = PeriodCalculationRequest(
        ccnl_id="igiene-ambientale-utilitalia",
        level_code="Q",
        employer=EmployerProfile(headcount=Headcount(20), solidarity_fund_covered=True),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        contract_type=Permanent(),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert permanent_amount(ctx) == Decimal("10.00")


def test_probation_still_running_on_the_last_day_owes_nothing() -> None:
    """Probation ending on 31 March: still on probation on the last day, EUR 0."""
    assert permanent_amount(_ctx(probation_until=date(2026, 3, 31))) == Decimal(0)


def test_probation_ending_mid_month_owes_nothing() -> None:
    """Probation ending on 15 March: the worker is out by 31 March, EUR 10.00."""
    ctx = _ctx(probation_until=date(2026, 3, 15))
    assert permanent_amount(ctx) == Decimal("10.00")


def test_a_fixed_term_worker_owes_nothing() -> None:
    """The fixed fee is for permanent contracts only: a fixed term pays EUR 0."""
    assert permanent_amount(_ctx(contract=FixedTerm())) == Decimal(0)


def test_an_executive_not_covered_by_the_fund_owes_nothing() -> None:
    """The fund does not cover executives: a dirigente pays EUR 0."""
    ctx = _ctx(category=WorkerCategory.DIRIGENTE)
    assert permanent_amount(ctx) == Decimal(0)


def test_no_fund_or_no_fixed_amount_owes_nothing() -> None:
    """Without a fund, or a fund with no fixed amount, nothing is owed."""
    assert permanent_amount(_ctx(fund=None)) == Decimal(0)
    assert permanent_amount(_ctx(fund=_WITHOUT_FIXED)) == Decimal(0)


def test_a_confirmed_employer_keeps_the_fund_and_no_issue_is_raised() -> None:
    """Coverage confirmed: the agreement's fund is the one charged, no blocker."""
    ctx = _ctx()
    assert covered_fund(ctx) is _FUND
    assert solidarity_coverage_issue(ctx) is None


@pytest.mark.parametrize(
    ("covered", "contract", "blocked"),
    [
        (True, Permanent(), False),
        (False, Permanent(), False),
        (None, Permanent(), True),
        (None, FixedTerm(), False),
    ],
)
def test_rail_ordinary_contributions_require_confirmed_employer_coverage(
    covered: bool | None, contract: Permanent | FixedTerm, *, blocked: bool
) -> None:
    """D.I. 99296/2017: unknown coverage blocks only potentially liable workers."""
    request = PeriodCalculationRequest(
        ccnl_id="trasporto-ferroviario-agens",
        level_code="D1",
        employer=EmployerProfile(
            headcount=Headcount(100), solidarity_fund_covered=covered
        ),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        contract_type=contract,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    fund = covered_fund(ctx)
    issue = solidarity_coverage_issue(ctx)

    if covered:
        assert fund is not None
        assert fund is ctx.contract.ccnl.parameters.solidarity_fund
    else:
        assert fund is None
    if blocked:
        assert issue is not None
        assert (issue.code, issue.fact, issue.blocks) == (
            "missing_fact",
            "solidarity_fund_covered",
            True,
        )
        assert issue.status is CalculationStatus.INCOMPLETE
        assert issue.capability == "inps_employer"
        assert "its ordinary contribution is withheld" in issue.message
    else:
        assert issue is None
