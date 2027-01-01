"""The INPS decisions of a run: their reason, status, inputs and amounts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.ceiling.services import IvsCeiling
from italian_payroll_engine.contribution.decision.services import inps_decisions
from italian_payroll_engine.contribution.minimum_base.results import (
    MinimumBase,
    MinimumBaseReason,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.period.step.services import run_amounts, run_events
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.period.step.services import RunAmounts

_HISTORY = ContributionHistory(date(2000, 1, 1))


@pytest.fixture(scope="module")
def run() -> tuple[RunContext, _EventTotals, RunAmounts]:
    """Give a March run of a Metalmeccanico operaio C3.

    Returns:
        Its context, its event totals and its amounts.
    """
    ctx = run_context(category=WorkerCategory.OPERAIO)
    totals = run_events(ctx).totals
    return ctx, totals, run_amounts(ctx, totals)


def _ivs(ytd: int, history: ContributionHistory | None) -> IvsCeiling:
    return IvsCeiling(Decimal(122295), Decimal(ytd), Decimal(2158), history, None)


def test_the_ordinary_rates_are_recorded_with_the_base(
    run: tuple[RunContext, _EventTotals, RunAmounts],
) -> None:
    """2,158.26 of pay, contributed on 2,158: 9.49% of it is 204.79."""
    ctx, totals, amounts = run

    employee, employer = inps_decisions(ctx, totals, amounts)

    for decision in (employee, employer):
        assert decision.reason_code == "rates_applied"
        assert decision.status is CalculationStatus.FINAL
        assert decision.rule == "inps/2026/industria:inps"
        assert decision.rule_version == "2026.1"
        assert decision.source is not None
        assert decision.inputs["base"] == Decimal(2158)
        assert decision.inputs["ytd_base"] == Decimal(0)
        assert decision.inputs["ivs_ceiling"] == "not_applied"
        assert decision.inputs["actual_base"] == Decimal("2158.26")
    assert employee.capability == "inps_employee"
    assert employee.inputs["rate"] == Decimal("0.0949")
    assert employee.amount == Decimal("204.79")
    assert employer.capability == "inps_employer"
    assert employer.inputs["rate"] == Decimal("0.3128")
    assert employer.amount == amounts.contribution_breakdown.employer


@pytest.mark.parametrize(
    ("ivs", "state"),
    [
        (None, "not_applied"),
        (_ivs(1000, _HISTORY), "applied"),
        (_ivs(122000, None), "undetermined"),
        # A history hired before 1996 is not capped.
        (_ivs(122000, ContributionHistory(date(1990, 1, 1))), "applied"),
    ],
)
def test_how_the_massimale_entered_is_recorded(
    run: tuple[RunContext, _EventTotals, RunAmounts],
    ivs: IvsCeiling | None,
    state: str,
) -> None:
    """Without a history, a base over the massimale leaves the amounts open."""
    ctx, totals, amounts = run
    if ivs is not None and ivs.history is not None:
        state = "applied" if ivs.applies else "not_applied"

    employee, employer = inps_decisions(ctx, totals, replace(amounts, ivs_ceiling=ivs))

    assert employee.inputs["ivs_ceiling"] == state
    open_ = state == "undetermined"
    expected = CalculationStatus.INCOMPLETE if open_ else CalculationStatus.FINAL
    assert (employee.status, employer.status) == (expected, expected)
    assert (employee.amount is None, employer.amount is None) == (open_, open_)
    assert employee.reason_code == "rates_applied"


def test_a_minimum_that_cannot_be_fixed_leaves_the_amounts_open(
    run: tuple[RunContext, _EventTotals, RunAmounts],
) -> None:
    """The reason of the decisions says so."""
    ctx, totals, amounts = run
    minimum = MinimumBase(
        Decimal("2158.26"), Decimal(2500), MinimumBaseReason.PARTIAL_MONTH
    )

    decisions = inps_decisions(ctx, totals, replace(amounts, minimum_base=minimum))

    for decision in decisions:
        assert decision.reason_code == "minimum_base_undetermined"
        assert decision.status is CalculationStatus.INCOMPLETE
        assert decision.amount is None
        assert decision.inputs["minimum_base_reason"] == "partial_month"


def test_domestic_work_pays_flat_hourly_contributions() -> None:
    """The decisions record the base alone and the amounts of the run."""
    ctx = run_context(
        "lavoro-domestico-non-convivente",
        "B",
        weekly_hours=WeeklyHours(Decimal(20)),
        contributable_hours=ContributableHours(Decimal(86)),
    )
    totals = run_events(ctx).totals
    amounts = run_amounts(ctx, totals)
    breakdown = amounts.contribution_breakdown

    employee, employer = inps_decisions(ctx, totals, amounts)

    base = amounts.inps_base(ctx.monthly_gross + totals.inps_base)
    assert employee.reason_code == employer.reason_code == "domestic_hourly_rates"
    assert dict(employee.inputs) == {"base": base}
    assert employee.amount == breakdown.employee
    assert employer.amount == breakdown.employer
    assert employee.status is CalculationStatus.FINAL
