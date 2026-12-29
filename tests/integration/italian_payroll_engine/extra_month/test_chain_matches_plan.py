"""Chained payslips pay the extra month the year plan pays.

Commercio level 4 hired on 1 January 2026, an absence that suspends the
accrual from 1 to 31 March (160 hours at 10 EUR).  The year plan pays the
quattordicesima for 5 of 12 months, 743.23 EUR; the same runs computed one
by one, each opening with the closing state of the run before, read the
suspended month from the windows of the state and pay the same, with the
same decision and the same windows left after it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine, PeriodInput, PeriodResult
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.run.models import RunKind
from tests.unit.italian_payroll_engine.builders import year_plan

_ENGINE = PayrollEngine.bundled()
_ABSENCE = AbsenceEvent(
    event_date=date(2026, 3, 1),
    hours=Decimal(160),
    hourly_rate=Decimal(10),
    end_date=date(2026, 3, 31),
    suspends_accrual=True,
)


def _rateo(result: object) -> dict[str, object]:
    (decision,) = [
        d
        for d in result.decisions  # type: ignore[attr-defined]
        if d.capability == "base_salary" and "months" in d.inputs
    ]
    return {k: decision.inputs[k] for k in ("kind", "months", "fraction")}


@pytest.mark.census("commercio-confcommercio")
def test_the_chained_fourteenth_reads_the_suspended_month() -> None:
    """5/12 and 743.23 EUR both ways, with the same decision and windows."""
    plan = year_plan(
        2026,
        "commercio-confcommercio",
        "4",
        events={3: (_ABSENCE,)},
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    year = _ENGINE.calculate_competence_year(plan)
    planned = {r.run.run_id: r for r in year.period_results if r.run is not None}
    state = PeriodState.zero()
    chained: dict[str, PeriodResult] = {}
    for result in year.period_results:
        run = result.run
        assert run is not None
        single = _ENGINE.calculate_period(
            PeriodInput(
                run=run,
                payment_date=result.payment_date,
                employment=plan.employment_for(run, result.payment_date),
                employer=plan.employer,
                facts=plan.facts_for(run),
                prior_year=plan.prior_year,
                current_year=plan.current_year,
                opening_state=state,
            )
        )
        state = single.closing_state
        chained[run.run_id] = single
        if run.run_kind is RunKind.FOURTEENTH:
            break
    key = next(
        k for k, r in chained.items() if r.run and r.run.run_kind is RunKind.FOURTEENTH
    )

    assert planned[key].period_gross == chained[key].period_gross == Decimal("743.23")
    assert _rateo(planned[key]) == _rateo(chained[key])
    assert _rateo(chained[key])["months"] == "5"
    assert (
        planned[key].closing_state.accrual.extra_month_windows
        == chained[key].closing_state.accrual.extra_month_windows
    )
