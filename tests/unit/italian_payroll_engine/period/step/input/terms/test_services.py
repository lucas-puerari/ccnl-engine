"""The presence terms distinguish work during a night from overtime."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import ContributableHours, WeeklyHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import presence_terms
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize("hourly_rate", [None, Decimal("7.45")])
def test_presence_level_rejects_overtime_even_with_a_caller_rate(
    hourly_rate: Decimal | None,
) -> None:
    """Domestic CCNL art. 11 c. 2: activity during presence must be presence work."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="lavoro-domestico-convivente",
        level_code="PRESENZA_NOTTE",
        employer=EmployerProfile(headcount=Headcount(1)),
        weekly_hours=WeeklyHours(Decimal(30)),
        contributable_hours=ContributableHours(Decimal(130)),
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(2), hourly_rate=hourly_rate),),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    with pytest.raises(InvalidInputError) as error:
        presence_terms(ctx)
    assert (error.value.feature, error.value.field) == (
        "overtime",
        "PeriodFacts.events",
    )
    assert str(error.value) == (
        "level PRESENZA_NOTTE is paid for a presence: the work asked for in it is "
        "not overtime, state it as a PresenceWorkEvent"
    )
