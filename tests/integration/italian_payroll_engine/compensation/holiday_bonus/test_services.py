"""The Ceramica gratifica feriale reads the absences of the months closed.

Hired on 1 January 2026, an absence suspends the accrual for all of March:
the July gratifica (art. 44) pays January to June less March, 5/12 of 12%
of minimo and IPO, both in the year plan and in the July payslip computed
alone on the state the earlier payslips closed:

- industria C1: 270.78 x 5 / 12 = 112.825 -> 112.83;
- sanitaria A: 327.81 x 5 / 12 = 136.5875 -> 136.59.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine, PeriodInput
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.run.models import RunKind
from tests.unit.italian_payroll_engine.builders import year_plan

_ENGINE = PayrollEngine.bundled()
_MARCH = AbsenceEvent(
    event_date=date(2026, 3, 1),
    end_date=date(2026, 3, 31),
    hours=Decimal(176),
    hourly_rate=Decimal(10),
    suspends_accrual=True,
)


def _bonus(items: object) -> Decimal:
    return sum(
        (i.amount for i in items if i.item_id.startswith("holiday_bonus")),  # type: ignore[attr-defined]
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "amount"),
    [
        ("ceramica-industria-confindustria", "C1", "112.83"),
        ("ceramica-sanitaria-stoviglieria-confindustria", "A", "136.59"),
    ],
    ids=["industria-C1", "sanitaria-A"],
)
def test_july_pays_the_months_less_the_suspended_one(
    ccnl: str, level: str, amount: str
) -> None:
    """Five twelfths, from the plan and from the chained state."""
    plan = year_plan(
        2026,
        ccnl,
        level,
        events={3: (_MARCH,)},
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    year = _ENGINE.calculate_competence_year(plan)
    state = PeriodState.zero()
    planned = chained = Decimal(-1)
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
        if run.run_kind is RunKind.REGULAR and run.month == 7:
            planned, chained = _bonus(result.pay_items), _bonus(single.pay_items)
            break

    assert planned == chained == Decimal(amount)
