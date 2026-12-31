"""Pay bases for leave valued by accrual hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.change.stretch.models import MonthChains
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.settlement.valuation.services import (
    _exit_hours_shares,
    _proportional_chain,
)
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_FIRST = date(2026, 7, 1)
_CHANGE = date(2026, 7, 16)
_FERIE = LeaveBucket.FERIE
_FULL = MonthlyPayChain(_D(2000), _D(0), ())


def test_exit_pay_floor_does_not_count_an_hours_change_twice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Known days get twice closing pay; unknown ones keep 1.5 times closing."""
    monkeypatch.setattr(
        "italian_payroll_engine.leave.settlement.valuation.services.run_pay_share",
        lambda _: _D(0),
    )
    half = _FULL.scaled_for_part_time(_D("0.5"))
    whole_week, half_week = WeeklyHours(_D(40)), WeeklyHours(_D(20))
    segments = (
        MonthSegment(_FIRST, "4", whole_week),
        MonthSegment(_CHANGE, "4", half_week),
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            month_chains=MonthChains(
                _FULL.scaled_for_part_time(_D("0.75")),
                _FULL,
                ((_FIRST, _FULL), (_CHANGE, half)),
                (_FULL, _FULL),
            ),
            request=SimpleNamespace(
                weekly_hours=half_week,
                full_time_weekly_hours=whole_week,
                month_segments=segments,
            ),
            cp=SimpleNamespace(year=2026),
            contract=SimpleNamespace(tctx=SimpleNamespace(payment=_CHANGE)),
        ),
    )
    balance = LeaveBalance(_FERIE, 2026, _D(240), _D(0), hours_lots=((_D(120), _D(1)),))
    assert _exit_hours_shares(
        ctx, LeaveTerms(None, "test", "1"), LeaveAccount((balance,)), _D(1000)
    ) == {_FERIE: _D("1.75")}


@pytest.mark.parametrize("stretches", [False, True])
def test_only_proportional_allowances_enter_the_supplement(*, stretches: bool) -> None:
    """Select the closing full-time chain and leave out flat allowances."""
    monthly = TimeSeries(
        periods=(ValidityPeriod(valid_from=_FIRST, valid_until=None, value=_D(1)),)
    )
    flat = Allowance(
        code="flat", description="Flat", monthly=monthly, part_time_proportionable=False
    )
    scaled = Allowance(code="scaled", description="Scaled", monthly=monthly)
    allowances = ((flat, _D(500)), (scaled, _D(50)))
    closing = MonthlyPayChain(_D(2000), _D(20), allowances)
    chain = (
        MonthChains(_FULL, _FULL, full_stretches=(_FULL, closing))
        if stretches
        else MonthChains(closing, closing)
    )
    ctx = cast("RunContext", SimpleNamespace(month_chains=chain))
    assert _proportional_chain(ctx) == MonthlyPayChain(
        _D(2000), _D(20), ((scaled, _D(50)),)
    )
