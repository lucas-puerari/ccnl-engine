"""Edilizia ANCE art. 78 puts supplementary compensation in the TFR."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.hourly.supplementary.rules import (
    supplementary_tfr,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.types import OvertimeKind


@pytest.mark.parametrize(
    ("kind", "weighted"),
    [
        (OvertimeKind.WEEKDAY, 0),
        (OvertimeKind.SUPPLEMENTARY, 12),
        (OvertimeKind.SUPPLEMENTARY_NIGHT, 12),
    ],
)
def test_only_supplementary_compensation_enters_the_tfr_quota(
    kind: OvertimeKind, weighted: int
) -> None:
    """Ten supplementary hours count as twelve at the art. 24(3) hourly rate.

    January level 1: the minimum and contingenza make 1,579.49 over 173;
    EDR is excluded and the paid holiday is not a supplementary hour.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id="edilizia-ance",
        level_code="1",
        category=WorkerCategory.OPERAIO,
        period_id=PeriodId(2026, 1),
        payment_date=date(2026, 1, 27),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ordinary_hours_worked=ContributableHours(Decimal("86.5")),
        paid_holiday_days=PaidHolidayDays(1),
        events=(OvertimeEvent(date(2026, 1, 15), Decimal(10), kind=kind),),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    expected = (Decimal("1579.49") / 173 * weighted / Decimal("13.5")).quantize(
        Decimal("0.01")
    )
    assert supplementary_tfr(ctx) == expected
