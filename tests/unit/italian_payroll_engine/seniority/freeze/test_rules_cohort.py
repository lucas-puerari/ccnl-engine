"""CED art. 166: increments only for the staff in service on 31 December 2018.

Stesura of 9 March 2022, p. 106: "La normativa sulla maturazione degli
scatti di anzianità [...] continuerà viceversa ad essere applicata
esclusivamente per il personale in forza al 31-12-2018"; five biennial
increments, 4th level 30 EUR.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.seniority.freeze.rules import months_in_cohort

_JANUARY = date(2026, 1, 1)


@pytest.mark.parametrize(
    ("months", "expected"),
    [(84, 84), (85, 85), (83, 0), (12, 0)],
)
def test_months_in_cohort(months: int, expected: int) -> None:
    """84 whole months separate 31 December 2018 from 1 January 2026."""
    assert months_in_cohort(months, date(2018, 12, 31), _JANUARY) == expected


@pytest.mark.parametrize(
    ("hired_on", "expected"),
    [(date(2018, 12, 31), 84), (date(2019, 1, 1), 0)],
)
def test_the_hire_date_decides_when_stated(hired_on: date, expected: int) -> None:
    """In service on 31 December 2018, or hired the day after."""
    assert months_in_cohort(84, date(2018, 12, 31), _JANUARY, hired_on) == expected


def test_no_cohort_keeps_the_months() -> None:
    """A CCNL without hired_until counts every month."""
    assert months_in_cohort(12, None, _JANUARY) == 12
