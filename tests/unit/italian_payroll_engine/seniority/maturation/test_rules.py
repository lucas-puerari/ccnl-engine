"""The cutoff a matured step is read at, on each side of its boundaries."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.maturation.rules import (
    matured_amount,
    next_january_months,
    seniority_months_at,
    step_month,
    step_service_date,
)


def _since(day: date) -> SeniorityFact:
    return SeniorityFact.since(day, SenioritySource.EMPLOYER_RECORDS)


@pytest.mark.parametrize(
    ("pay", "days", "cutoff"),
    [
        (date(2026, 3, 1), 15, date(2026, 3, 15)),
        (date(2026, 2, 1), 27, date(2026, 2, 1)),
    ],
    ids=["sixteen-days-left", "no-day-leaves-enough"],
)
def test_the_remaining_days_cutoff(pay: date, days: int, cutoff: date) -> None:
    """More than ``days`` days follow the cutoff; February stops at the 1st."""
    assert step_service_date(pay, days) == cutoff


@pytest.mark.parametrize(
    ("ended", "month"),
    [
        (date(2026, 3, 30), date(2026, 2, 1)),
        (date(2026, 3, 31), date(2026, 3, 1)),
    ],
    ids=["the-day-before", "on-the-anniversary"],
)
def test_a_leaver_counts_the_month_once_the_anniversary_is_reached(
    ended: date, month: date
) -> None:
    """Service from the 31st: short of it, February is the last month."""
    assert step_month(date(2026, 3, 1), date(2024, 1, 31), ended) == month


@pytest.mark.parametrize(
    ("since", "competence", "months"),
    [
        (date(2024, 3, 20), date(2026, 3, 1), 24),
        (date(2024, 1, 31), date(2026, 2, 1), 25),
        (date(2026, 3, 15), date(2026, 3, 1), 0),
    ],
    ids=["mid-month-anniversary", "day-missing-in-february", "hire-month"],
)
def test_the_calendar_clock_counts_from_month_to_month(
    since: date, competence: date, months: int
) -> None:
    """March 2024 to March 2026 is 24 months; January 2024 to February 25."""
    assert seniority_months_at(_since(since), competence, "same_month") == months


@pytest.mark.parametrize(
    ("ended", "months"),
    [(date(2026, 3, 19), 23), (date(2026, 3, 20), 24), (date(2026, 3, 21), 24)],
    ids=["day-before", "on", "day-after"],
)
def test_the_calendar_clock_of_a_leaver(ended: date, months: int) -> None:
    """The month of March 2026 counts from the anniversary on the 20th."""
    fact = _since(date(2024, 3, 20))

    assert seniority_months_at(fact, date(2026, 3, 1), "same_month", ended) == months


@pytest.mark.parametrize(
    ("anniversary", "last_day", "months"),
    [(10, 5, 23), (10, 9, 23), (10, 10, 24), (10, 11, 24), (15, 31, 24), (16, 31, 23)],
)
def test_remaining_days_require_both_a_completed_step_and_calendar_room(
    anniversary: int, last_day: int, months: int
) -> None:
    """The last day worked is inclusive; more than 15 calendar days must remain."""
    fact = _since(date(2024, 3, anniversary))
    pay = date(2026, 3, 1)
    assert seniority_months_at(fact, pay, 15, pay.replace(day=last_day)) == months


def test_a_month_completed_on_the_second_is_not_of_the_year_before() -> None:
    """71 months on 31 December and on 1 January: all of them are eligible."""
    assert next_january_months(_since(date(2021, 1, 2)), date(2027, 1, 1), 71) == 71


def test_a_hire_of_december_keeps_its_credited_months() -> None:
    """No month completes around the new year: the 6 credited stay."""
    assert next_january_months(_since(date(2026, 12, 15)), date(2027, 1, 1), 6) == 6


def test_an_increment_takes_the_amount_of_the_first_of_its_month() -> None:
    """A tranche of 2 June does not price the increment started that month."""
    turn = date(2025, 6, 2)
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2025, 1, 1), valid_until=turn, value=Decimal(10)
            ),
            ValidityPeriod(valid_from=turn, valid_until=None, value=Decimal(20)),
        )
    )

    total = matured_amount(
        series, 1, date(2025, 8, 1), seniority_months=14, first_cadence=12, cadence=12
    )

    assert total == Decimal(10)
