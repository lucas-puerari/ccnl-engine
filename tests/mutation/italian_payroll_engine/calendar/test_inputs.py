"""What a calendar override may change, and what it says when it may not."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.models import WorkCalendar
from tests.mutation.italian_payroll_engine.refusals import assert_refused

_PAYMENT_MONTH = CalendarOverrideReason.PAYMENT_MONTH
_BETTER = CalendarOverrideReason.MORE_FAVOURABLE_TREATMENT
_ONE_EXTRA = WorkCalendar.from_additional_months(2026, 13)
_TWO_EXTRAS = WorkCalendar.from_additional_months(2026, 14, fourteenth_payment_month=7)


def _resolve(
    calendar: WorkCalendar, reason: CalendarOverrideReason, standard: WorkCalendar
) -> WorkCalendar:
    return CalendarOverride(calendar, reason, "agreement").resolve(standard)


@pytest.mark.parametrize(
    ("calendar", "reason", "standard"),
    [
        (_TWO_EXTRAS, _PAYMENT_MONTH, _TWO_EXTRAS),
        (_TWO_EXTRAS, _BETTER, _ONE_EXTRA),
    ],
)
def test_an_override_that_keeps_its_reason_is_the_calendar_of_the_year(
    calendar: WorkCalendar, reason: CalendarOverrideReason, standard: WorkCalendar
) -> None:
    """A moved payment keeps the months; better treatment adds to them."""
    assert _resolve(calendar, reason, standard) == calendar


@pytest.mark.parametrize(
    ("calendar", "reason", "standard", "message"),
    [
        (
            _TWO_EXTRAS,
            _PAYMENT_MONTH,
            _ONE_EXTRA,
            (
                "a payment_month override must keep the CCNL extra months and "
                "fractions unchanged; use more_favourable_treatment to grant more"
            ),
        ),
        (
            _TWO_EXTRAS,
            _BETTER,
            _TWO_EXTRAS,
            (
                "a more_favourable_treatment override must add an extra month or "
                "raise a fraction; use payment_month to only move payments"
            ),
        ),
    ],
)
def test_an_override_against_its_reason_is_refused(
    calendar: WorkCalendar,
    reason: CalendarOverrideReason,
    standard: WorkCalendar,
    message: str,
) -> None:
    """The message says which reason allows what."""
    assert_refused(
        partial(_resolve, calendar, reason, standard),
        message,
        None,
        "calendar_override",
    )


@pytest.mark.parametrize(
    ("paid_in", "window_start"), [(12, 2), (7, 7), (6, 1)], ids=str
)
def test_a_window_that_does_not_end_at_the_payment_is_refused(
    paid_in: int, window_start: int
) -> None:
    """The twelve months start the month after the payment month."""
    thirteenth = replace(
        _ONE_EXTRA.extra_months[0],
        payment_month=paid_in,
        accrual_window_start_month=window_start,
        max_fraction=Decimal(1),
    )
    calendar = replace(_ONE_EXTRA, extra_months=(thirteenth,))
    start = {12: 1, 7: 8, 6: 7}[paid_in]

    assert_refused(
        partial(_resolve, calendar, _PAYMENT_MONTH, _ONE_EXTRA),
        f"the thirteenth extra month paid in month {paid_in} must accrue over the "
        f"12 months ending in its payment month "
        f"(accrual_window_start_month={start}); got {window_start}, which pays "
        f"less than its fraction",
        None,
        "calendar_override",
    )


def test_an_override_of_another_year_is_refused() -> None:
    """The message gives both years."""
    standard = WorkCalendar.from_additional_months(2027, 13)

    assert_refused(
        partial(_resolve, _ONE_EXTRA, _PAYMENT_MONTH, standard),
        "calendar override year 2026 does not match the payroll year 2027",
        None,
        "calendar_override",
    )
