"""The months a year does not cover still weigh the ratei at their hours.

``universita-tecnologi-aran``, level TECNOLOGO, hired on 1 January 2026 at
40 hours of 40, 20 hours from 16 March.  Its table starts on 25 February:
January and February are not computed and the year is not payable.  The
tredicesima weighs January and February at full time, March at 15 days of
40 and 16 of 20 hours (0.741935), April to December at half time, on every
path: 1,736.95.  The window the March run opens records that weight, not
three months at March's ratio.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.inputs import EmploymentChange, WeeklyHours
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.paths import four_paths

_FULL = WeeklyHours(Decimal(40))


def test_the_months_before_the_table_weigh_at_their_hours() -> None:
    """The same tredicesima on the four paths, January and February left out."""
    worker = replace(
        commercio_l4(),
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        weekly_hours=_FULL,
        full_time_weekly_hours=_FULL,
    )
    change = EmploymentChange(date(2026, 3, 16), weekly_hours=WeeklyHours(Decimal(20)))
    plan = year(worker, changes=(change,))
    plan = replace(plan, employer=replace(plan.employer, contractual_funds=None))

    paths = four_paths(plan, "2026-12-thirteenth")

    assert set(paths.gross().values()) == {Decimal("1736.95")}
    summaries = paths.summaries()
    assert summaries["tax"] == summaries["resumed"] == summaries["competence"]
    assert not paths.competence.is_payable
    uncovered = PayrollEngine.bundled().calculate_competence_year(plan).uncovered_runs
    assert {u.payment.run_id.month for u in uncovered} == {1, 2}
