"""A month the hours change inside accrues its rateo once, at both hours.

Commercio level 4 hired on 1 January 2026, full time to half time (or the
reverse) on a day other than the first.  The month accrues on its whole
days, whatever each stretch would reach alone, and weighs its rateo by
the hours of each stretch over its calendar days: between half and one
rateo at full time.  The plan resumed from the state of any month pays the
runs left as the plan run without a break, and closes on the same state.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    PayrollEngine,
)
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine import CompetenceYearPlan, PeriodResult
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.year.results import CompetenceYearResult

_ENGINE = PayrollEngine.bundled()
_FULL = WeeklyHours(Decimal(40))


def _hours(value: int) -> WeeklyHours:
    return WeeklyHours(Decimal(value))


#: Changes of hours: the day and the hours from it.
_SCENARIOS: dict[str, tuple[int, tuple[tuple[date, int], ...]]] = {
    "28-day month": (40, ((date(2026, 2, 15), 20),)),
    "31-day month": (40, ((date(2026, 3, 16), 20),)),
    "30-day month": (40, ((date(2026, 4, 16), 20),)),
    "half to full": (20, ((date(2026, 3, 16), 40),)),
    "two changes": (40, ((date(2026, 3, 16), 20), (date(2026, 5, 10), 30))),
}


@cache
def _plan(name: str) -> CompetenceYearPlan:
    start, changes = _SCENARIOS[name]
    employment = replace(
        commercio_l4(), weekly_hours=_hours(start), full_time_weekly_hours=_FULL
    )
    return year(
        employment,
        changes=tuple(
            EmploymentChange(day, weekly_hours=_hours(hours)) for day, hours in changes
        ),
    )


@cache
def _continuous(name: str) -> CompetenceYearResult:
    return _ENGINE.calculate_competence_year(_plan(name))


def _runs(results: tuple[PeriodResult, ...]) -> list[tuple[str, Decimal, Decimal]]:
    return [
        (str(r.run.run_id if r.run else None), r.period_gross, r.period_net)
        for r in results
    ]


def _weight(state: PeriodState, kind: ExtraMonthKind) -> Decimal:
    (window,) = (w for w in state.accrual.extra_month_windows if w.kind is kind)
    assert window.weighted is not None
    return window.weighted


@pytest.mark.parametrize("name", list(_SCENARIOS))
def test_a_plan_resumed_after_may_pays_the_same_runs(name: str) -> None:
    """Every run after May and the closing state equal the run without a break."""
    full = _continuous(name)
    may = full.period_results[4]
    resumed = _ENGINE.calculate_competence_year(
        replace(_plan(name), opening_state=may.closing_state)
    )

    assert _runs(resumed.period_results) == _runs(full.period_results[5:])
    assert resumed.closing_state == full.closing_state


def test_a_plan_resumed_after_any_run_pays_the_same_runs() -> None:
    """The 16 March change, resumed after each run of the year."""
    full = _continuous("31-day month")
    for index, run in enumerate(full.period_results[:-1]):
        resumed = _ENGINE.calculate_competence_year(
            replace(_plan("31-day month"), opening_state=run.closing_state)
        )
        assert _runs(resumed.period_results) == _runs(
            full.period_results[index + 1 :]
        ), run.run
        assert resumed.closing_state == full.closing_state, run.run


@pytest.mark.parametrize(
    ("name", "month"), [("28-day month", 2), ("31-day month", 3), ("30-day month", 4)]
)
def test_the_month_of_the_change_weighs_one_rateo_at_both_hours(
    name: str, month: int
) -> None:
    """40 then 20 hours inside the month: a weight above one half, below one."""
    runs = {
        r.run.month: r for r in _continuous(name).period_results if r.run is not None
    }
    for kind in (ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH):
        before = _weight(runs[month - 1].closing_state, kind)
        after = _weight(runs[month].closing_state, kind)
        assert Decimal("0.5") < after - before < 1


def test_a_year_without_an_employment_period_weighs_the_whole_month() -> None:
    """No hire date stated: the whole March is employed.

    40 hours to the 15th and 20 from the 16th: each rateo March adds weighs
    (15 + 16 / 2) / 31 of one at full time.
    """
    employment = replace(
        commercio_l4(),
        employment_period=None,
        weekly_hours=_FULL,
        full_time_weekly_hours=_FULL,
    )
    change = EmploymentChange(date(2026, 3, 16), weekly_hours=_hours(20))
    runs = {
        r.run.month: r
        for r in _ENGINE.calculate_competence_year(
            year(employment, changes=(change,))
        ).period_results
        if r.run is not None
    }
    ratio = (15 + 16 * Decimal("0.5")) / 31
    for kind in (ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH):
        before = _weight(runs[2].closing_state, kind)
        assert _weight(runs[3].closing_state, kind) - before == ratio
