"""A promotion inside a month: each level for its days, one month in all.

Commercio Confcommercio, promoted from level 5 to level 4 on Thursday 16
July 2026 (Art. 118: the new level from the promotion).  The CCNL daily
quota is a twenty-sixth of Monday to Saturday: July 2026 has 27 such days,
13 before the 16th and 14 from it, so the month pays 13/27 of level 5 and
14/27 of level 4, each component rounded apart:

- paga base 1,136.07 x 13/27 = 547.00 and 1,257.46 x 14/27 = 652.02;
- contingenza/EDR 521.94 x 13/27 = 251.30 and 524.22 x 14/27 = 271.82;
- terzo elemento 2.07 x 13/27 = 1.00 and 2.07 x 14/27 = 1.07.

No text says how the month is split: the run reports the engine limitation
``mid_month_level_change``.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import PayrollEngine, PeriodInput
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.run.models import RunKind
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ENGINE = PayrollEngine.bundled()
_CENT = Decimal("0.01")


def _money(value: Decimal) -> Decimal:
    return value.quantize(_CENT, rounding=ROUND_HALF_UP)


def _split(before: str, after: str) -> Decimal:
    return _money(Decimal(before) * 13 / 27) + _money(Decimal(after) * 14 / 27)


def _plan_runs() -> dict[int, PeriodResult]:
    plan = year_plan(
        2026,
        "commercio-confcommercio",
        "5",
        seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset(),
    )
    plan = replace(
        plan, employment_changes=(EmploymentChange(date(2026, 7, 16), level_code="4"),)
    )
    year = _ENGINE.calculate_competence_year(plan)
    return {
        r.run.month: r
        for r in year.period_results
        if r.run is not None and r.run.run_kind is RunKind.REGULAR
    }


def test_july_pays_each_level_for_its_days() -> None:
    """Base, contingenza and terzo elemento split 13/27 and 14/27."""
    july = _plan_runs()[7]
    base = _split("1136.07", "1257.46")
    contingenza = _split("521.94", "524.22")
    terzo = _split("2.07", "2.07")

    assert (base, contingenza, terzo) == (
        Decimal("1199.02"),
        Decimal("523.12"),
        Decimal("2.07"),
    )
    assert july.period_gross == base + contingenza + terzo
    assert "mid_month_level_change" not in {lim.id for lim in july.limitations}


def test_the_months_around_pay_one_level_each() -> None:
    """June all at level 5, August all at level 4."""
    runs = _plan_runs()
    assert runs[6].period_gross == Decimal("1136.07") + Decimal("521.94") + Decimal(
        "2.07"
    )
    assert runs[8].period_gross == Decimal("1257.46") + Decimal("524.22") + Decimal(
        "2.07"
    )
    assert "mid_month_level_change" not in {lim.id for lim in runs[8].limitations}


def test_a_single_run_pays_what_the_plan_pays() -> None:
    """A July run alone, with the promotion on its seniority."""
    july = _plan_runs()[7]
    single = _ENGINE.calculate_period(
        PeriodInput(
            run=july.run,  # type: ignore[arg-type]
            payment_date=july.payment_date,
            employment=replace(
                year_plan(2026, "commercio-confcommercio", "4").employment,
                seniority=SeniorityFact(
                    0,
                    date(2026, 1, 1),
                    SenioritySource.PAYSLIP,
                    promotion=SeniorityPromotion(date(2026, 7, 16), "5"),
                ),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                roles=frozenset(),
            ),
            employer=year_plan(2026, "commercio-confcommercio", "4").employer,
            facts=year_plan(2026, "commercio-confcommercio", "4").default_facts,
        )
    )
    assert single.period_gross == july.period_gross
