"""Which worker has days off in the quota of the waiting days."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.inputs import WorkPattern
from italian_payroll_engine.sickness.term.pattern.rules import with_days_off
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_QUOTA = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))
_EIGHT, _ZERO = Decimal(8), Decimal(0)
_THREE_DAYS = WorkPattern((_EIGHT,) * 3 + (_ZERO,) * 4)


def _context(pattern: WorkPattern | None, hourly: Decimal | None = None) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(work_pattern=pattern, full_time_week_days=5),
            proration=SimpleNamespace(hourly=hourly),
        ),
    )


def test_the_weekdays_without_hours_are_off() -> None:
    """Monday to Wednesday: Thursday to Sunday are off, the quota is kept."""
    quota = with_days_off(_QUOTA, _context(_THREE_DAYS))
    assert quota == DailyQuota(
        DailyDivisorMethod.BY_26, Decimal(26), days_off=frozenset({3, 4, 5, 6})
    )


@pytest.mark.parametrize(
    "pattern",
    [
        pytest.param(None, id="unstated"),
        pytest.param(WorkPattern((Decimal(4),) * 5 + (_ZERO,) * 2), id="horizontal"),
        pytest.param(WorkPattern(months=frozenset({1, 2, 3})), id="months"),
    ],
)
def test_without_a_vertical_week_no_day_is_off(pattern: WorkPattern | None) -> None:
    """No pattern, one of every day of the week, one of the year."""
    assert with_days_off(_QUOTA, _context(pattern)) is _QUOTA


def test_a_quota_of_calendar_days_has_no_day_off() -> None:
    """A thirtieth is of every day of the month, worked or not."""
    quota = DailyQuota(DailyDivisorMethod.BY_30, Decimal(30))
    assert with_days_off(quota, _context(_THREE_DAYS)) is quota


def test_a_worker_paid_by_the_hour_has_no_day_off() -> None:
    """No sick day is taken off the pay of the hours worked."""
    context = _context(_THREE_DAYS, hourly=Decimal(10))
    assert with_days_off(_QUOTA, context) is _QUOTA


def test_no_quota_stays_none() -> None:
    """A CCNL without a daily divisor has nothing to change."""
    assert with_days_off(None, _context(_THREE_DAYS)) is None
