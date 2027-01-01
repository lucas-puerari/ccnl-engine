"""Direct checks of pricing and guards for exceptional higher duty hours."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    HigherDuties,
    LevelHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.duties.services import (
    with_level_hours,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.proration.results import RunProration
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 3, 1)


@pytest.fixture
def context() -> RunContext:
    """Build a monthly-paid worker without exceptional hours.

    Returns:
        The run context with the original monthly proration.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="sanita-privata-aiop-aris",
        level_code="C",
        category=WorkerCategory.IMPIEGATO,
        opening_state=PeriodState.zero(),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset(),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _price(ctx: RunContext, request: PeriodCalculationRequest) -> RunProration:
    return with_level_hours(
        ctx.proration, request, ctx.contract, ctx.worker_category, bundled_repository()
    )


def _hours(level: str, hours: int) -> ContributableHours:
    return ContributableHours(
        Decimal(156), at_levels=(LevelHours(level, Decimal(hours)),)
    )


def test_price_only_higher_hours(context: RunContext) -> None:
    """A tie is non-prevalent; 78/156 multiplies the EUR 150.26 gap by half."""
    request = replace(context.request, ordinary_hours_worked=_hours("D", 78))
    priced = _price(context, request)
    assert priced.hourly is None
    assert priced.duty_pay is not None
    assert priced.duty_pay[1] == Decimal("75.13")
    assert priced.rules[-1][0].endswith(":monthly_duty_hours")


@pytest.mark.parametrize(
    ("level", "hours", "segments", "duties", "message"),
    [
        ("D", 79, (), (), "must not predominate"),
        ("D", 16, (MonthSegment(_DAY, "C"),), (), "one employment level"),
        ("D", 16, (), (HigherDuties("D", _DAY),), "one employment level"),
        ("B", 16, (), (), "is not above"),
    ],
)
def test_price_rejects_incompatible_facts(
    context: RunContext,
    level: str,
    hours: int,
    segments: tuple[MonthSegment, ...],
    duties: tuple[HigherDuties, ...],
    message: str,
) -> None:
    """Do not treat predominant work, monthly stretches or lower work as hours."""
    request = replace(
        context.request,
        ordinary_hours_worked=_hours(level, hours),
        month_segments=segments,
        higher_duties=duties,
    )
    with pytest.raises(InvalidInputError, match=message):
        _price(context, request)
