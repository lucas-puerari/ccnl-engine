"""Ratei matured at other hours in the year before keep their weight.

Commercio level 4 hired on 1 January 2026: the quattordicesima of June 2027
accrues from July 2026 to June 2027.  Full time in 2026 and half time in
2027, or the reverse, give six ratei at 100% and six at 50%: both pay nine
twelfths of the full-time month, the same amount, in the plan and in a
quattordicesima computed alone on the closing state of May.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun, PeriodInput
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine import CompetenceYearPlan
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.year.results import CompetenceYearResult

_ENGINE = PayrollEngine.bundled()
_FULL = WeeklyHours(Decimal(40))


def _at(hours: int) -> Employment:
    return replace(
        commercio_l4(),
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=_FULL,
    )


def _years(first: int, second: int) -> tuple[CompetenceYearPlan, CompetenceYearResult]:
    y2026 = _ENGINE.calculate_competence_year(year(_at(first)))
    plan = replace(year(_at(second), opening_state=y2026.next_opening_state), year=2027)
    return plan, _ENGINE.calculate_competence_year(plan)


def _fourteenth(result: CompetenceYearResult) -> Decimal:
    return next(
        r.period_gross
        for r in result.period_results
        if r.run is not None and r.run.run_kind is RunKind.FOURTEENTH
    )


def test_a_change_of_hours_at_new_year_weighs_each_rateo() -> None:
    """40 then 20 hours and 20 then 40 hours pay the same fourteenth."""
    _, full = _years(40, 40)
    _, down = _years(40, 20)
    _, up = _years(20, 40)
    expected = (_fourteenth(full) * Decimal(9) / 12).quantize(Decimal("0.01"))

    assert _fourteenth(down) == pytest.approx(expected, abs=Decimal("0.05"))
    assert _fourteenth(up) == pytest.approx(expected, abs=Decimal("0.05"))


def test_a_single_fourteenth_reads_the_weight_of_its_window() -> None:
    """Alone, on the state the plan closes June with, it pays the same."""
    plan, down = _years(40, 20)
    runs = {r.run.run_id: r for r in down.period_results if r.run is not None}
    planned = runs["2027-06-fourteenth"]
    (window,) = [
        w
        for w in runs["2027-06-regular"].closing_state.accrual.extra_month_windows
        if w.kind is ExtraMonthKind.FOURTEENTH and w.payment_year == 2027
    ]
    single = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.fourteenth(2027, 6),
            payment_date=planned.payment_date,
            employment=plan.employment,
            employer=plan.employer,
            facts=plan.default_facts,
            prior_year=plan.prior_year,
            current_year=plan.current_year,
            opening_state=runs["2027-06-regular"].closing_state,
        )
    )

    assert (window.matured, window.weighted) == (Decimal(12), Decimal(9))
    assert single.period_gross == planned.period_gross
