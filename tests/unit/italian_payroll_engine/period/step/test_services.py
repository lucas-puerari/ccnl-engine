"""The amounts and event stages preserve their own bases and postings."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import (
    run_amounts,
    run_decisions,
    run_events,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.fixture
def autoscuole() -> RunContext:
    """Use a UNASCA level 3 worker at half time.

    Returns:
        The June context without variable pay.
    """
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 6),
            payment_date=date(2026, 6, 26),
            ccnl_id="autoscuole-unasca",
            level_code="3",
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=PeriodState.zero(),
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ),
        bundled_repository(),
        bundled_policies(),
    )


def test_amounts_are_calculated_on_the_hourly_floor(autoscuole: RunContext) -> None:
    """INPS circ. 6/2026 §4: EUR 8.72 on 20 hours/week for 26/6 weeks."""
    run = run_amounts(autoscuole, variable_events(autoscuole)[0])
    floor = Decimal("8.72") * 20 * 26 / 6
    assert run.minimum_base is not None
    assert run.minimum_base.minimum == floor.quantize(Decimal("0.01"), ROUND_HALF_UP)
    expected_base = floor.quantize(Decimal(1), ROUND_HALF_UP)
    # The statutory worker IVS (9.19%) is charged on the rounded base.
    ivs = next(
        c for c in run.contribution_breakdown.components if c.name == "ivs_employee"
    )
    assert ivs.base == expected_base
    assert ivs.amount == (expected_base * Decimal("0.0919")).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )


@pytest.mark.parametrize(("actual", "base"), [(755, 756), (756, 756), (757, 757)])
def test_inps_base_does_not_reduce_pay_above_the_floor(
    autoscuole: RunContext, actual: int, base: int
) -> None:
    """The floor of EUR 755.73 is applied before rounding to the whole euro."""
    run = run_amounts(autoscuole, variable_events(autoscuole)[0])
    assert run.inps_base(Decimal(actual)) == Decimal(base)


def test_run_events_return_contractual_absence_in_each_base() -> None:
    """Two hours at EUR 10 reduce each base by EUR 20, as well as cash pay."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(20)),
        opening_state=PeriodState.zero(),
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(2), hourly_rate=Decimal(10)),),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    stage = run_events(ctx)
    assert (
        stage.totals.inps_base
        == stage.totals.irpef_base
        == stage.totals.tfr_base
        == -20
    )
    assert [item.amount for item in stage.items] == [Decimal(20)]
    assert [(entry.account, entry.amount) for entry in stage.entries] == [
        (AccountKind.EMPLOYEE_DEDUCTIONS, Decimal(20)),
    ]


def test_ivs_eligibility_follows_the_base_stages(autoscuole: RunContext) -> None:
    """The IVS eligibility decision sees the same rounded floor and follows IRPEF."""
    totals = variable_events(autoscuole)[0]
    decisions = run_decisions(autoscuole, totals, run_amounts(autoscuole, totals))
    assert tuple(decision.capability for decision in decisions[:6]) == (
        "base_salary",
        "inps_employee",
        "inps_employer",
        "tfr",
        "irpef",
        "ivs_ceiling_eligibility",
    )
    ceiling = decisions[5]
    # 2026 massimale (INPS circ. 6/2026); the base is EUR 8.72 x 20 x 26/6.
    assert ceiling.reason_code == "ceiling_not_reached"
    assert ceiling.amount is None
    assert ceiling.inputs["ceiling"] == Decimal(122295)
    assert ceiling.inputs["period_base"] == Decimal(756)
