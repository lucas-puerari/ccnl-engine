"""The maggiorazione of the hours past the CCNL week, for the holders of a role.

Laterizi art. 68: 5% of minimo and contingenza on the hours from 41 to 50 of
the discontinuous workers tied to the production cycle.  The long-week
minimo is already times hours/40, so the allowance is 5% x (h - 40) / h of
it: 1% at 50 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.working_time.week.long.models import LONG_WEEK_RATE
from italian_payroll_engine.working_time.week.long.rules import with_role_rate
from italian_payroll_engine.working_time.week.rules import with_week_divisor

_SLUG = "laterizi-industria-f021"


def _week(hours: int, *, role_rate: bool = True) -> tuple[set[str], list[bool]]:
    ccnl = load_ccnl(_SLUG)
    if not role_rate:
        rules = ccnl.work_rules
        assert rules is not None
        supplements = rules.time_supplements
        assert supplements is not None
        divisors = tuple(
            d.model_copy(update={"role_rate": None}) for d in supplements.week_divisors
        )
        supplements = supplements.model_copy(update={"week_divisors": divisors})
        rules = rules.model_copy(update={"time_supplements": supplements})
        ccnl = ccnl.model_copy(update={"work_rules": rules})
    week = with_week_divisor(ccnl, WeeklyHours(Decimal(hours)))
    assert week.work_rules is not None
    assert week.work_rules.time_supplements is not None
    excluded = set(week.work_rules.time_supplements.hourly_base_excluded)
    held = [
        any(a.code == LONG_WEEK_RATE for a in level.fixed_allowances)
        for level in week.levels
    ]
    return excluded, held


def test_the_allowance_of_a_week_of_fifty_hours() -> None:
    """1% of minimo and contingenza, to the cycle role, from the first minimo."""
    ccnl = load_ccnl(_SLUG)
    level = next(lv for lv in ccnl.levels if lv.code == "D")
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    rate = next(
        d.role_rate
        for d in rules.time_supplements.week_divisors
        if d.role_rate is not None
    )

    (allowance,) = [
        a
        for a in with_role_rate(level, rate, Decimal("1.25")).fixed_allowances
        if a.code == LONG_WEEK_RATE
    ]

    assert allowance.percentage_rate == Decimal("0.01")
    assert allowance.role == "ciclo_produttivo"
    assert allowance.percentage_base_allowances == ("CONTINGENZA",)
    assert not allowance.percentage_include_individual
    (period,) = allowance.monthly.periods
    assert period.value == 0
    assert period.valid_from == min(p.valid_from for p in level.base_salary.periods)
    assert period.valid_from < date(2026, 1, 1)


def test_the_long_week_adds_it_to_every_level_out_of_the_hourly_base() -> None:
    """Every level holds it, and the hourly base leaves it out."""
    excluded, held = _week(50)

    assert LONG_WEEK_RATE in excluded
    assert all(held)


def test_a_long_week_without_the_rate_adds_none() -> None:
    """A pay share alone scales the pay and adds no allowance."""
    excluded, held = _week(50, role_rate=False)

    assert LONG_WEEK_RATE not in excluded
    assert not any(held)


def test_the_allowance_keeps_the_source_of_the_rate() -> None:
    """Laterizi art. 68 backs the allowance."""
    ccnl = load_ccnl(_SLUG)
    level = next(lv for lv in ccnl.levels if lv.code == "D")
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    rate = next(
        d.role_rate
        for d in rules.time_supplements.week_divisors
        if d.role_rate is not None
    )

    held = with_role_rate(level, rate, Decimal("1.25")).fixed_allowances

    (allowance,) = (a for a in held if a.code == LONG_WEEK_RATE)
    assert allowance.provenance == rate.provenance
