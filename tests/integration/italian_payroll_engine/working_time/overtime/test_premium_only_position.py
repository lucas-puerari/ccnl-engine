"""Hours already in the pay take the premium alone at any position in the week.

Federmeccanica art. 5: the multi-week hours are paid "la retribuzione
relativa all'orario contrattuale settimanale normale sia nei periodi di
superamento che in quelli di minore prestazione"; stating the hours worked
before them in the week must not add the hour itself to the premium.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeKind


def _amount(event: OvertimeEvent) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (item,) = (i for i in result.pay_items if i.kind == "overtime_earning")
    return item.amount


def test_the_week_position_keeps_the_premium_alone() -> None:
    """4 multi-week hours at 15%, with or without the hours before them."""
    day = date(2026, 3, 10)
    plain = _amount(OvertimeEvent(day, Decimal(4), kind=OvertimeKind.MULTIWEEK))
    placed = _amount(
        OvertimeEvent(
            day,
            Decimal(4),
            kind=OvertimeKind.MULTIWEEK,
            weekly_hours_before=Decimal(40),
        )
    )

    assert placed == plain
    assert plain < Decimal(4) * Decimal(30) * Decimal("0.2")
