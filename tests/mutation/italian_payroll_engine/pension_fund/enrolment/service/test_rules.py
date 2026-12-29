"""The first month that owes the contributions of a fund."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.pension_fund.enrolment.service.rules import (
    first_due_month,
    month_number,
)

(_FARMACIE,) = load_ccnl("farmacie-private-h121").parameters.employer_funds
_LEGNO = load_ccnl("legno-arredamento-federlegno").parameters.employer_funds[0]


def test_the_months_are_numbered_from_the_year_zero() -> None:
    """January 2026 is 2026 x 12, December the eleventh after it."""
    assert month_number(date(2026, 1, 31)) == 24312
    assert month_number(date(2026, 12, 1)) == 24323


def test_the_first_month_is_six_after_the_start() -> None:
    """From 15 August 2025: February 2026."""
    first = first_due_month(_FARMACIE, date(2025, 8, 15))
    assert first == month_number(date(2026, 2, 1))


def test_no_wait_without_a_minimum_or_a_start() -> None:
    """A fund without a minimum service, a service not stated."""
    assert first_due_month(_LEGNO, date(2025, 8, 15)) == 0
    assert first_due_month(_FARMACIE, None) == 0
