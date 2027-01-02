"""The facts of the worker reach the pricing of the back pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input import services
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def test_the_terms_hold_the_worker_and_the_day_of_the_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Roles, service, level, category and half a week go to the back pay."""
    seen: list[_EventHandlerCtx] = []

    def process(
        _events: object, ctx: _EventHandlerCtx, *_rest: object
    ) -> tuple[_EventTotals, list[object]]:
        seen.append(ctx)
        return _EventTotals(*(Decimal(0),) * 7), []

    monkeypatch.setattr(services, "_process_events", process)
    seniority = SeniorityFact(90, date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    started = date(2024, 5, 1)
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(50)),
        opening_state=PeriodState.zero(),
        roles=frozenset({"cassiere"}),
        seniority=seniority,
        level_started_on=started,
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    services.variable_events(ctx)

    (base,) = seen
    terms = base.backpay
    assert terms is not None
    assert terms.ccnl is ctx.contract.ccnl
    assert terms.level is ctx.contract.level
    assert terms.part_time_ratio == Decimal("0.5")
    assert terms.roles == request.held_roles
    assert "cassiere" in terms.roles
    assert terms.seniority is seniority
    assert terms.level_started_on == started
    assert terms.category is WorkerCategory.IMPIEGATO
    assert terms.priced_on == ctx.contract.tctx.pay
