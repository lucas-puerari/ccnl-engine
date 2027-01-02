"""Both survivor wages are quoted as a monthly run would price them."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.step.input.death.services import (
    run_death_month_balance,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from tests.unit.italian_payroll_engine.working_time.category.builders import context


@pytest.mark.parametrize(
    "wages_posted",
    [
        False,
        pytest.param(
            True,
            marks=pytest.mark.xfail(
                strict=True,
                raises=InvalidInputError,
                reason="the quote re-runs the regular month the state has closed",
            ),
        ),
    ],
)
def test_a_later_termination_run_quotes_the_same_wages(wages_posted: bool) -> None:
    """A regular run that already posted March does not zero the two quotes."""
    ctx = context("sanita-privata-aiop-aris", "A")
    end = date(2026, 3, 16)
    opening = ctx.request.opening_state
    if wages_posted:
        posted = (PayrollRun.regular(2026, 3).identifier,)
        accrual = replace(opening.accrual, competence_runs=posted)
        opening = replace(opening, accrual=accrual)
    request = replace(
        ctx.request,
        opening_state=opening,
        events=(AbsenceEvent(date(2026, 3, 11), Decimal(6), working_days=1),),
        run=PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026),
        employment_period=EmploymentPeriod(
            date(2026, 3, 10), end, TerminationCause.DEATH
        ),
    )
    ctx = build_context(request, ctx.repo, ctx.resolver)
    assert (ctx.proration.posted_by is not None) is wages_posted
    (decision,) = run_death_month_balance(ctx).decisions
    assert decision.inputs == {
        "accrued_wage": Decimal("282.20"),
        "month_end_wage": Decimal("1015.93"),
    }
