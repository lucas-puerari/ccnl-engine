"""Imported extra-month windows checked against the employment (review M13)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.balance.validators import imported_window_errors
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind


def _window(
    matured: str, through: date = date(2026, 3, 31), *, known: bool = False
) -> ExtraMonthWindow:
    return ExtraMonthWindow(
        kind=ExtraMonthKind.FOURTEENTH,
        payment_year=2026,
        through=through,
        matured=Decimal(matured),
        days_known=known,
    )


@pytest.mark.parametrize(
    ("hired", "matured", "error"),
    [
        (date(2026, 1, 1), "3", None),
        (date(2026, 1, 31), "3", None),
        (date(2026, 1, 1), "4", "more than the 3 month"),
        (date(2026, 2, 15), "3", "more than the 2 month"),
        (date(2025, 7, 1), "9", None),
        (date(2025, 7, 1), "10", "more than the 9 month"),
        (date(2026, 3, 31), "1", None),
        (date(2026, 4, 1), "1", "before the hire on 2026-04-01"),
        (date(2026, 4, 1), "0", None),
    ],
)
def test_the_ratei_fit_the_months_of_the_employment(
    hired: date, matured: str, error: str | None
) -> None:
    """Each month touched up to ``through`` holds one rateo, none before the hire."""
    errors = imported_window_errors((_window(matured),), EmploymentPeriod(hired))
    if error is None:
        assert errors == ()
    else:
        (found,) = errors
        assert error in found


@pytest.mark.parametrize(
    ("first", "first_error"),
    [
        pytest.param(_window("6", known=True), (), id="known-days"),
        pytest.param(
            _window("1"),
            (
                (
                    "fourteenth 2026: 1 ratei through 2026-03-31, "
                    "before the hire on 2026-04-01"
                ),
            ),
            id="before-hire",
        ),
    ],
)
def test_an_earlier_window_does_not_prevent_checking_the_next(
    first: ExtraMonthWindow, first_error: tuple[str, ...]
) -> None:
    """Skip a known window or report a pre-hire window, then check the next one."""
    later = replace(
        _window("2", through=date(2026, 4, 30)), kind=ExtraMonthKind.THIRTEENTH
    )

    errors = imported_window_errors((first, later), EmploymentPeriod(date(2026, 4, 1)))

    later_error = (
        "thirteenth 2026: 2 ratei through 2026-04-30, more than the 1 month(s) of "
        "the employment from 2026-04-01"
    )
    assert errors == (*first_error, later_error)


def test_without_an_employment_nothing_is_checked() -> None:
    """No employment tracked: no bound to check against."""
    assert imported_window_errors((_window("12"),), None) == ()
