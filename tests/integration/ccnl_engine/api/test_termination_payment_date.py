"""Termination settles extra months and tax in the final employment month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollEngine, TaxYearPlan
from ccnl_engine.inputs import EmploymentPeriod, PeriodState
from tests.knowledge.ccnl_engine.builders_configuration import (
    commercio_l4,
    period,
    year,
)


@pytest.mark.parametrize("ended_on", [date(2026, 6, 30), date(2026, 7, 15)])
@pytest.mark.parametrize("api", ["competence", "tax"])
def test_termination_settles_before_extra_month_payment(
    ended_on: date, api: str
) -> None:
    """The July payment is not due after June termination; July accrues anew."""
    engine = PayrollEngine.bundled()
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), ended_on))
    plan = year(employment)
    result = (
        engine.calculate_competence_year(plan)
        if api == "competence"
        else engine.calculate_tax_year(TaxYearPlan(2026, (plan,)))
    )
    runs = result.period_results
    fourteenth = [
        r for r in runs if r.run is not None and r.run.run_id == "2026-06-fourteenth"
    ]
    assert len(fourteenth) == (0 if ended_on.month == 6 else 1)
    if fourteenth:
        assert fourteenth[0].payment_date == date(2026, 7, 1)
    final = next(
        r
        for r in runs
        if r.run is not None and r.run.run_id == f"2026-{ended_on.month:02d}-regular"
    )
    ratei = {
        item.month_number: item.quantity
        for item in final.pay_items
        if item.kind == "extra_month_earning"
    }
    expected = Decimal(6) / 12 if ended_on.month == 6 else Decimal(1) / 12
    assert ratei[14] == expected
    assert final.closing_state.cash.conguaglio is not None
    assert final.run is not None
    assert final.closing_state.cash.conguaglio.run_id == final.run.identifier


def test_single_payslip_termination_liquidates_june_ratei() -> None:
    """A stand-alone June payslip also settles the July-due entitlement."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 30)))
    engine = PayrollEngine.bundled()
    state = PeriodState.zero()
    for month in range(1, 6):
        state = engine.calculate_period(
            replace(period(employment, month), opening_state=state)
        ).closing_state
    result = engine.calculate_period(
        replace(period(employment, 6), opening_state=state)
    )
    assert any(
        item.kind == "extra_month_earning"
        and item.month_number == 14
        and item.quantity == Decimal(6) / 12
        for item in result.pay_items
    )
    assert result.closing_state.cash.conguaglio is not None
