"""Equality and schedule edges of the INPS minimum base."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.minimum_base.models import MonthPosition
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.contribution.minimum_base.rules import resolve_minimum_base
from tests.mutation.italian_payroll_engine.contribution.minimum_base.test_rules import (
    _DAILY_PAID,
    _OTD,
    _PRIVATE,
    _PUBLIC,
)

_D = Decimal


@pytest.mark.parametrize(("days", "equal"), [(None, "1344.20"), (25, "1292.50")])
def test_daily_paid_at_exact_bound_or_minimum(days: int | None, equal: str) -> None:
    """26 or 25 days at €51.70; equality needs no raise and no missing fact."""
    position = replace(_OTD, presence_days=days)
    actual = _D(equal)
    result = resolve_minimum_base(_DAILY_PAID, actual, position)
    assert (result.actual, result.bound, result.compared, result.base) == (
        actual,
        actual,
        actual,
        actual,
    )
    assert result.reason is MinimumBaseReason.ABOVE_MINIMUM


def test_monthly_pay_equal_to_the_bound_does_not_read_absence_facts() -> None:
    """At 26 x €58.13 = €1,511.38, no day count can raise the pay."""
    pay = _D("1511.38")
    result = resolve_minimum_base(_PRIVATE, pay, MonthPosition(pay))
    assert (result.base, result.bound, result.minimum, result.reason) == (
        pay,
        pay,
        None,
        MinimumBaseReason.ABOVE_MINIMUM,
    )


def test_public_span_containing_saturday_needs_a_calendar() -> None:
    """March 27 and 28 can be one or two scheduled days; no guess on €50 pay."""
    span = (date(2026, 3, 27), date(2026, 3, 28))
    result = resolve_minimum_base(_PUBLIC, _D(50), MonthPosition(_D(50), span=span))
    assert (result.base, result.reason) == (
        _D(50),
        MinimumBaseReason.MONTHLY_DAYS_UNSOURCED,
    )
