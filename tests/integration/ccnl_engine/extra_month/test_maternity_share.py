"""The share of the tredicesima a compulsory maternity leave is paid at.

ANASTE pays the rateo of a month the compulsory maternity leave alone makes
accrue at 20% (art. 45 c. 23).  Level 4, hired on 1 January 2026:

- leave from March to July: 7 + 5 x 0.20 = 8 months, 1,068.07, also for
  the tredicesima computed alone on the state of November;
- 40 to 20 hours from 1 July, the leave from January to May: 5 x 0.20 + 1
  + 6 x 0.50 = 5 months, 667.54; the leave from August to December: 6 +
  0.50 + 5 x 0.50 x 0.20 = 7 months, 934.56.  The share and the hours
  weigh each month together.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollEngine, PeriodInput
from ccnl_engine.events import MaternityLeaveEvent
from ccnl_engine.inputs import EmploymentChange, WeeklyHours
from tests.knowledge.ccnl_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)
from tests.knowledge.ccnl_engine.paths import four_paths

_ANASTE = replace(
    commercio_l4(),
    ccnl_id="istituzioni-servizi-socio-assistenziali-anaste",
    weekly_hours=WeeklyHours(Decimal(40)),
    full_time_weekly_hours=WeeklyHours(Decimal(40)),
)
_HALF = EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(20)))


def _leave(first: int) -> dict[int, object]:
    return {
        month: replace(
            RESIDENT_ALGHERO,
            events=(
                MaternityLeaveEvent(
                    date(2026, month, 1),
                    date(2026, month, monthrange(2026, month)[1]),
                ),
            ),
        )
        for month in range(first, first + 5)
    }


@pytest.mark.parametrize(
    ("first", "changes", "gross"),
    [
        (3, (), Decimal("1068.07")),
        (1, (_HALF,), Decimal("667.54")),
        (8, (_HALF,), Decimal("934.56")),
    ],
    ids=["march-to-july", "leave-at-full-time", "leave-at-half-time"],
)
def test_each_month_weighs_its_share_and_its_hours(
    first: int, changes: tuple[EmploymentChange, ...], gross: Decimal
) -> None:
    """The tredicesima on the four paths, with the same state and decisions."""
    plan = year(_ANASTE, periods=_leave(first), changes=changes)  # type: ignore[arg-type]
    paths = four_paths(plan, "2026-12-thirteenth")

    assert set(paths.gross().values()) == {gross}
    summaries = paths.summaries()
    assert all(s == summaries["competence"] for s in summaries.values())


def test_a_state_without_its_weight_pays_the_whole_rateo() -> None:
    """A state of an earlier schema records no weight: the share is not known.

    The tredicesima computed alone on it pays the twelve months whole, in
    the worker's favour, as it does for a change of hours it cannot see.
    """
    plan = year(_ANASTE, periods=_leave(3))  # type: ignore[arg-type]
    paths = four_paths(plan, "2026-12-thirteenth")
    november = PayrollEngine.bundled().calculate_competence_year(plan)
    state = next(
        r.closing_state
        for r in november.period_results
        if r.run is not None and r.run.run_id == "2026-12-regular"
    )
    unweighted = replace(
        state,
        accrual=replace(
            state.accrual,
            extra_month_windows=tuple(
                replace(w, weighted=None) for w in state.accrual.extra_month_windows
            ),
        ),
    )
    run = paths.single.run
    assert run is not None
    alone = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=paths.single.payment_date,
            employment=plan.employment_for(run, paths.single.payment_date),
            employer=plan.employer,
            facts=plan.facts_for(run),
            current_year=plan.current_year,
            prior_year=plan.prior_year,
            opening_state=unweighted,
        )
    )
    assert alone.period_gross == Decimal("1602.10")
