"""The ratei follow the calendar the plan runs on, into the next year.

Alimentari PMI level 4, full time, hired on 1 January 2026, whose clause
(art. 49) names no accrual period, with the quattordicesima paid in May, June
or July in 2026 and 2027 by a calendar override.  On 31 December 2026 its
window holds the months from the month after its payment: 7, 6 or 5.  The
quattordicesima of 2027, opened on the closing state of 2026, stored and read
back, pays twelve twelfths whatever the month.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine import CompetenceYearPlan, PayrollEngine, PeriodResult
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
    WorkCalendar,
)
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.paths import reloaded

_ENGINE = PayrollEngine.bundled()


def _plan(calendar_year: int, month: int) -> CompetenceYearPlan:
    override = CalendarOverride(
        calendar=WorkCalendar.from_additional_months(
            calendar_year, 14, fourteenth_payment_month=month
        ),
        reason=CalendarOverrideReason.PAYMENT_MONTH,
        note=f"quattordicesima paid in month {month}",
    )
    worker = replace(commercio_l4(), ccnl_id="alimentari-pmi-unionalimentari")
    return replace(year(worker), year=calendar_year, calendar_override=override)


def _fourteenth(results: tuple[PeriodResult, ...]) -> PeriodResult:
    return next(
        r for r in results if r.run is not None and r.run.run_kind is RunKind.FOURTEENTH
    )


@pytest.mark.parametrize(("month", "ratei"), [(5, 7), (6, 6), (7, 5)])
def test_the_window_follows_the_month_the_plan_pays_it(month: int, ratei: int) -> None:
    """December 2026 prints and records the ratei since the payment month."""
    first = _ENGINE.calculate_competence_year(_plan(2026, month))
    (december,) = (
        r
        for r in first.period_results
        if r.run is not None and r.run.run_id == "2026-12-regular"
    )
    (window,) = (
        w
        for w in december.closing_state.accrual.extra_month_windows
        if w.kind.value == ExtraMonthKind.FOURTEENTH.value
    )
    (progress,) = (
        p
        for p in december.progressives.extra_months
        if p.kind.value == ExtraMonthKind.FOURTEENTH.value
    )
    assert (window.payment_year, window.matured) == (2027, Decimal(ratei))
    assert progress.months == ratei

    second = _ENGINE.calculate_competence_year(
        replace(_plan(2027, month), opening_state=reloaded(first.next_opening_state))
    )
    paid = _fourteenth(second.period_results)
    decision = next(d for d in paid.decisions if d.inputs.get("kind") == "fourteenth")
    assert decision.inputs["months"] == "12"
    assert decision.inputs["fraction"] == 1
