"""The ratei decision tells what scaled the rateo.

Commercio level 4, 40 hours until 15 March and 20 from the 16th: the
tredicesima opens on the November state, eleven ratei weighing their hours,
and pays the twelfth at December's half time.  The decision carries the
run's ratio, the window it read and the scale, so the amount is explained
by them: (weight + 1 x 0.5) / (12 x 0.5).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.inputs import EmploymentChange, WeeklyHours
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
    year,
)

_FULL = WeeklyHours(Decimal(40))


def test_the_decision_explains_the_scale() -> None:
    """Scale from the state's weight, the matured ratei and the run's hours."""
    worker = replace(commercio_l4(), weekly_hours=_FULL, full_time_weekly_hours=_FULL)
    change = EmploymentChange(date(2026, 3, 16), weekly_hours=WeeklyHours(Decimal(20)))
    result = PayrollEngine.bundled().calculate_competence_year(
        year(worker, changes=(change,))
    )
    thirteenth = next(
        r
        for r in result.period_results
        if r.run is not None and r.run.run_id == "2026-12-thirteenth"
    )
    (decision,) = (
        d for d in thirteenth.decisions if d.reason_code == "extra_month_ratei_counted"
    )
    inputs = decision.inputs

    assert inputs["hours_ratio"] == Decimal("0.5")
    assert inputs["state_through"] == "2026-11-30"
    assert inputs["state_matured"] == Decimal(11)
    assert inputs["state_liquidated"] == Decimal(0)
    assert inputs["state_days_known"] == "true"
    weight = inputs["state_weighted"]
    assert isinstance(weight, Decimal)
    expected = (weight + Decimal("0.5")) / (Decimal(12) * Decimal("0.5"))
    assert inputs["scale"] == expected


def test_a_run_without_a_window_says_none() -> None:
    """A tredicesima computed alone on no state: no window read, scale one."""
    request = replace(period(commercio_l4(), 12), run=PayrollRun.thirteenth(2026, 12))
    result = PayrollEngine.bundled().calculate_period(request)
    (decision,) = (
        d for d in result.decisions if d.reason_code == "extra_month_ratei_counted"
    )
    assert decision.inputs["scale"] == Decimal(1)
    assert decision.inputs["state_weighted"] == "none"
    assert decision.inputs["state_days_known"] == "none"
