"""Direct checks of proration when a hire starts after non-working days."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.proration.results import RunProration
from italian_payroll_engine.compensation.proration.rules import MonthProration
from italian_payroll_engine.compensation.proration.services import _scheduled_month
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from tests.mutation.italian_payroll_engine.compensation.proration.test_services import (
    _request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CHAIN = MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=())


@pytest.mark.parametrize(
    ("case", "first", "last", "covered", "warned", "pay"),
    [
        ("default", date(2026, 8, 3), date(2026, 8, 31), True, True, 2600),
        ("stated", date(2026, 8, 3), date(2026, 8, 31), True, False, 2600),
        ("pattern", date(2026, 8, 3), date(2026, 8, 31), True, False, 2600),
        ("rota", date(2026, 8, 3), date(2026, 8, 31), False, False, 2500),
        ("rota_pattern", date(2026, 8, 3), date(2026, 8, 31), True, False, 2600),
        ("sunday_only", date(2026, 2, 2), date(2026, 2, 28), True, False, 2600),
        ("full_quota", date(2026, 8, 3), date(2026, 8, 31), True, False, 2600),
    ],
)
def test_scheduled_month(
    case: str,
    first: date,
    last: date,
    covered: bool,
    warned: bool,
    pay: int,
) -> None:
    """The omitted August Saturday costs 100 without a covered schedule."""
    pattern = (
        WorkPattern(weekday_hours=(Decimal(8),) * 5 + (Decimal(0),) * 2)
        if case in {"pattern", "rota_pattern"}
        else None
    )
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(**{
            **vars(_request(first, month=first.month, pattern=pattern)),
            "rota": object() if case in {"rota", "rota_pattern"} else None,
            "full_time_week_days": 5 if case == "stated" else None,
        }),
    )
    span = (first, last)
    quota = MonthProration.of(DailyDivisorMethod.BY_26, span)
    assert quota is not None
    if case == "full_quota":
        quota = replace(quota, divisor=Decimal(25))
    table = RunProration(span=span, proration=quota)
    found = _scheduled_month(
        table, request, load_ccnl("metalmeccanico-federmeccanica"), None
    )
    assert found.schedule_covered is covered
    assert found.proration == quota
    assert found.span == span
    assert found.apply(_CHAIN).base == Decimal(pay)
    if warned:
        notice = found.notice
        assert notice is not None
        assert (notice.code, notice.status, notice.cause, notice.blocks) == (
            "missing_fact",
            CalculationStatus.PROVISIONAL,
            IssueCause.FACT,
            False,
        )
        assert (notice.capability, notice.fact) == (
            "base_salary",
            "full_time_week_days",
        )
        assert notice.message == (
            "the run pays the whole month on the default five-day week, "
            "but a six-day week would leave a working day outside employment; "
            "state Employment.full_time_week_days"
        )
    else:
        assert found.notice is None
