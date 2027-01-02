"""Cemento art. 76, dismissal and resignation (CCNL 2025, PDF pp. 184-185).

Service up to 5 years: 15 days for the areas esecutiva and qualificata, 30
for specialistica and concettuale, 60 for direttiva; over 5 and up to 10: 1,
2, 3 months; over 10: 1 month and 15 days, 3, 4 months, counted from the day
after the act is received. Resignation takes two thirds of those terms.

AE1 hired in 2023: (1,217.75 + 513.24 + 10.33 + 7.70) x 13 / 12 = 1,894.77 a
month; 15 days are half a month, 947.39. On resignation 10 days are a third
of a month, 631.59.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_SHORT, _MIDDLE, _LONG = date(2023, 1, 1), date(2018, 1, 1), date(2012, 1, 1)


@pytest.mark.census("cemento-calce-gesso-industria")
@pytest.mark.parametrize(
    ("levels", "hired", "last_day"),
    [
        (("AE1", "AQ1", "AQ2"), _SHORT, "2026-03-25"),
        (("AS1", "AS3", "AC1", "AC3"), _SHORT, "2026-04-09"),
        (("AD1", "AD3"), _SHORT, "2026-05-09"),
        (("AE1", "AQ2"), _MIDDLE, "2026-04-10"),
        (("AS1", "AC3"), _MIDDLE, "2026-05-10"),
        (("AD1", "AD3"), _MIDDLE, "2026-06-10"),
        (("AE1", "AQ2"), _LONG, "2026-04-25"),
        (("AS1", "AC3"), _LONG, "2026-06-10"),
        (("AD1", "AD3"), _LONG, "2026-07-10"),
    ],
    ids=[
        "low-short",
        "mid-short",
        "high-short",
        "low-middle",
        "mid-middle",
        "high-middle",
        "low-long",
        "mid-long",
        "high-long",
    ],
)
def test_the_last_day_of_the_notice(
    levels: tuple[str, ...], hired: date, last_day: str
) -> None:
    """The indemnity runs to the last day of the term of the area and service."""
    for level in levels:
        worker = Leaver("cemento-calce-gesso-industria", level, hired)
        due = decision(terminate(worker, date(2026, 3, 10)), "notice_indemnity_due")

        assert due.inputs["notice_first_day"] == "2026-03-11"
        assert due.inputs["notice_last_day"] == last_day


@pytest.mark.census("cemento-calce-gesso-industria")
def test_the_indemnity_of_fifteen_days() -> None:
    """Half a month of the global pay with the thirteenth."""
    worker = Leaver("cemento-calce-gesso-industria", "AE1", _SHORT)
    due = decision(terminate(worker, date(2026, 3, 10)), "notice_indemnity_due")

    assert due.amount == Decimal("947.39")


@pytest.mark.census("cemento-calce-gesso-industria")
def test_resignation_reduces_fifteen_days_to_ten() -> None:
    """The worker owes EUR 631.59 for ten days if none of the notice was worked."""
    worker = Leaver("cemento-calce-gesso-industria", "AE1", _SHORT)
    withheld = decision(
        terminate(worker, date(2026, 3, 10), TerminationCause.RESIGNATION),
        "notice_withheld_from_worker",
    )
    assert withheld.inputs["unworked_days"] == "10"
    assert withheld.amount == Decimal("631.59")
