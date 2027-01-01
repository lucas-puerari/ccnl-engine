"""Projection of fund elements beside the recurring pay chain."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.fund.health.services import FundOutcome
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.projection.services import (
    upcoming_adjustments,
)
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)


def _context(
    base: str,
    seniority: str = "0",
    allowance: str = "0",
    *,
    gross: str = "100",
    kind: RunKind = RunKind.REGULAR,
) -> RunContext:
    request = period(
        commercio_l4(EmploymentPeriod(date(2026, 1, 1))), 5
    ).calculation_request()
    ctx = build_context(request, bundled_repository(), bundled_policies())
    value = Decimal(allowance)
    item = Allowance(
        code="A",
        description="Allowance",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 1, 1), valid_until=None, value=value
                ),
            )
        ),
    )
    chain = MonthlyPayChain(Decimal(base), Decimal(seniority), ((item, value),))
    return replace(
        ctx,
        regular_chain=chain,
        chain=chain,
        upcoming_gross=Decimal(gross),
        funds=FundOutcome(elements=Decimal(10)),
        renewal=None,
        payment=PaymentId(PayrollRunId(2026, 5, kind), date(2026, 5, 27)),
    )


def test_seniority_counts_in_full_month() -> None:
    """100 upcoming over 80 + 20 gives one month of 10 elements."""
    assert upcoming_adjustments(_context("80", "20")) == (Decimal(10), Decimal(0))


def test_allowance_counts_in_full_month() -> None:
    """100 upcoming over 80 + 20 gives one month of 10 elements."""
    assert upcoming_adjustments(_context("80", allowance="20")) == (
        Decimal(10),
        Decimal(0),
    )


def test_zero_upcoming_does_not_read_funds() -> None:
    """No upcoming slots need neither a projection nor a fund assessment."""
    ctx = _context("100", gross="0")
    with patch(
        "italian_payroll_engine.period.step.input.projection.services.run_funds"
    ) as funds:
        assert upcoming_adjustments(ctx) == (Decimal(0), Decimal(0))
        funds.assert_not_called()


def test_zero_full_month_returns_zero() -> None:
    """A zero denominator is guarded even with upcoming gross."""
    assert upcoming_adjustments(_context("0")) == (Decimal(0), Decimal(0))


def test_one_euro_full_month_is_projected() -> None:
    """A positive one-euro full month is not excluded: 100 / 1 x 10."""
    assert upcoming_adjustments(_context("1")) == (Decimal(1000), Decimal(0))


def test_one_euro_upcoming_is_projected() -> None:
    """One euro upcoming over a 100 month: 1 / 100 x 10."""
    ctx = _context("100", gross="1")
    assert upcoming_adjustments(ctx) == (Decimal("0.10"), Decimal(0))


@pytest.mark.parametrize("kind", [RunKind.THIRTEENTH, RunKind.FOURTEENTH])
def test_extra_month_does_not_project_fund_elements(kind: RunKind) -> None:
    """An extra-month fund element is not carried to future regular slots."""
    assert upcoming_adjustments(_context("100", kind=kind)) == (Decimal(0), Decimal(0))
