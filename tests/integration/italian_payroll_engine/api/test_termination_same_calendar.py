"""The single payslip and the year plan close a termination alike.

Federmeccanica C3 impiegato, 1 January to 16 December 2026, every run paid
on the 28th.  The clause sets no day for the tredicesima, so both APIs pay
it on the day of the December run, the 28th, after the termination: the
December payslip liquidates it (2,211.43) with the conguaglio.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.inputs import EmploymentPeriod, PeriodState, WorkerCategory
from italian_payroll_engine.pay_item.models import ExtraMonthEarning
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    federmeccanica_c3,
    period,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.pay_item.models import PayItem

_THIRTEENTH = Decimal("2211.43")


def _employment() -> Employment:
    return replace(
        federmeccanica_c3(WorkerCategory.IMPIEGATO),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 16)),
    )


def _thirteenth(items: tuple[PayItem, ...]) -> Decimal:
    return sum(
        (
            i.amount
            for i in items
            if isinstance(i, ExtraMonthEarning) and i.month_number == 13
        ),
        Decimal(0),
    )


def test_chained_payslips_close_december_like_the_year_plan() -> None:
    """Same tredicesima, gross and conguaglio on the December payslip."""
    engine = PayrollEngine.bundled()
    employment = _employment()
    state = PeriodState.zero()
    for month in range(1, 12):
        state = engine.calculate_period(
            replace(period(employment, month), opening_state=state)
        ).closing_state
    single = engine.calculate_period(
        replace(period(employment, 12), opening_state=state)
    )
    planned = next(
        r
        for r in engine.calculate_competence_year(year(employment)).period_results
        if r.run is not None and r.run.run_id == "2026-12-regular"
    )

    assert _thirteenth(planned.pay_items) == _THIRTEENTH
    assert _thirteenth(single.pay_items) == _THIRTEENTH
    assert single.period_gross == planned.period_gross
    assert single.closing_state.cash.conguaglio is not None
    assert planned.closing_state.cash.conguaglio is not None
