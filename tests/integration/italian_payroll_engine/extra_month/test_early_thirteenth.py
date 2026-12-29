"""A tredicesima paid before the ordinary run of December, on every path.

Commercio level 4, full time to 20 hours from 1 December 2026: the
tredicesima of 24 December comes before the ordinary pay of the 28th.
Eleven ratei at full time and December at half time are 11.5 months at
full time, 1,742.98 gross, as a competence year, a tax year, a plan
resumed on November and a run computed alone on November.  Paid after the
ordinary run, December counts once.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.inputs import EmploymentChange, WeeklyHours
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.paths import four_paths

_HALF = EmploymentChange(date(2026, 12, 1), weekly_hours=WeeklyHours(Decimal(20)))


def test_the_early_tredicesima_weighs_december_at_its_hours() -> None:
    """1,742.98 on the four paths, with the same state and decisions."""
    paths = four_paths(year(commercio_l4(), changes=(_HALF,)), "2026-12-thirteenth")

    assert set(paths.gross().values()) == {Decimal("1742.98")}
    summaries = paths.summaries()
    assert all(s == summaries["competence"] for s in summaries.values())


def test_a_tredicesima_after_the_ordinary_run_counts_december_once() -> None:
    """Paid on 31 December, after the ordinary run of the 28th: the same."""
    plan = year(
        commercio_l4(),
        changes=(_HALF,),
        payment_dates={"2026-12-thirteenth": date(2026, 12, 31)},
    )
    paths = four_paths(plan, "2026-12-thirteenth")

    assert set(paths.gross().values()) == {Decimal("1742.98")}
    summaries = paths.summaries()
    assert all(s == summaries["competence"] for s in summaries.values())
