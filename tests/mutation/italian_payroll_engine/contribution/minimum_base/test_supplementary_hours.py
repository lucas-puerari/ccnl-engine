"""Paid supplementary hours enter the part-time INPS minimum."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.minimum_base.models import (
    HourlyMinimum,
    MinimumBaseRule,
    MonthPosition,
)
from italian_payroll_engine.contribution.minimum_base.month.rules import month_bound
from italian_payroll_engine.contribution.minimum_base.results import (
    MinimumBase,
    MinimumBaseReason,
)
from italian_payroll_engine.contribution.minimum_base.rules import (
    _counted,
    resolve_minimum_base,
)
from italian_payroll_engine.contribution.minimum_base.services import _position
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.event.total.handlers import (
    _EventAccumulator,
    _paid_supplementary_hours,
)
from italian_payroll_engine.events import BonusEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.models import OvertimeEarning
from italian_payroll_engine.pay_item.rounding.policies import contribution_base
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.run.types import PeriodId

_D = Decimal
_DAY = date(2026, 3, 10)
_RULE = MinimumBaseRule(
    daily=_D("58.13"),
    week_days=6,
    monthly_days=26,
    hourly=(HourlyMinimum(full_time_weekly_hours=_D(40), amount=_D("8.72")),),
)


@pytest.mark.parametrize("counted", [None, _D(104)])
def test_bound_and_floor_include_the_supplementary_hours(
    counted: Decimal | None,
) -> None:
    """104 x 8.72 = 906.88; 114 x 8.72 = 994.08, rounded to 994 instead of 950."""
    position = MonthPosition(
        month_pay=_D(950),
        weekly_hours=_D(24),
        full_time_weekly_hours=_D(40),
        counted_hours=counted,
        supplementary_hours=_D(10),
    )
    bound = month_bound(_RULE, position)
    assert bound == _D("994.08")
    actual = _D(950)
    result = MinimumBase(actual, bound, MinimumBaseReason.ABOVE_MINIMUM)
    assert _counted(_RULE, result, position).base == _D("994.08")
    assert contribution_base(
        resolve_minimum_base(_RULE, actual, position).base, whole_euro=True
    ) == _D(994)
    assert resolve_minimum_base(_RULE, _D(1000), position).base == _D(1000)


@pytest.mark.parametrize(
    ("kind", "hours"),
    [
        (OvertimeKind.ELASTIC_INCREASE, "6"),
        (OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE, "6"),
        (OvertimeKind.ELASTIC_PLACEMENT, "0"),
        (OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE, "0"),
    ],
)
def test_hours_added_by_an_elastic_clause_count_and_moved_ones_do_not(
    kind: OvertimeKind, hours: str
) -> None:
    """Added hours are paid beyond the contract; moved ones are in the pay."""
    paid = EventEffect(
        items=[
            OvertimeEarning(
                item_id="evt0",
                competence_period=CompetencePeriod(year=2026, month=3),
                payment_date=_DAY,
                quantity=_D(6),
                amount=_D(60),
            )
        ]
    )
    assert _paid_supplementary_hours(OvertimeEvent(_DAY, _D(6), kind=kind), paid) == (
        _D(hours)
    )


def test_only_paid_supplementary_events_enter_the_month_position() -> None:
    """Six daytime plus four night hours enter; banked and true overtime do not."""
    ctx = build_context(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(5)),
            ccnl_id="commercio-confcommercio",
            level_code="7",
            opening_state=PeriodState.zero(),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            weekly_hours=WeeklyHours(_D(24)),
            full_time_weekly_hours=WeeklyHours(_D(40)),
            events=(
                OvertimeEvent(_DAY, _D(6), _D(10), _D(1), OvertimeKind.SUPPLEMENTARY),
                OvertimeEvent(
                    _DAY, _D(4), _D(10), _D(1), OvertimeKind.SUPPLEMENTARY_NIGHT
                ),
                OvertimeEvent(_DAY, _D(9), _D(10), _D(0), OvertimeKind.SUPPLEMENTARY),
                OvertimeEvent(_DAY, _D(5), _D(10), _D(1)),
                BonusEvent(_DAY, _D(20)),
            ),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    paid = run_events(ctx)
    assert _position(ctx, paid.totals, use_schedule=False).supplementary_hours == _D(10)

    cap = RegimeCapAccount(_D(0))
    accumulator = _EventAccumulator(_D(0), _D(0), cap, cap)
    event = OvertimeEvent(_DAY, _D(6), kind=OvertimeKind.SUPPLEMENTARY)
    assert _paid_supplementary_hours(event, EventEffect()) == _D(0)
    accumulator.add(event, EventEffect())
    assert accumulator.totals().paid_supplementary_hours == _D(0)

    premium = EventEffect(items=[paid.items[0]])
    assert premium.items[0].amount > 0
    assert _paid_supplementary_hours(event, premium) == _D(6)
    accumulator.add(
        OvertimeEvent(_DAY, _D(6), kind=OvertimeKind.SUPPLEMENTARY, banked=True),
        premium,
    )
    assert accumulator.totals().paid_supplementary_hours == _D(0)
    accumulator.add(event, premium)
    assert accumulator.totals().paid_supplementary_hours == _D(6)
