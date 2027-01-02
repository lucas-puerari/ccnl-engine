"""Area Funzioni Locali art. 16 c. 1 (CCNL 2022-2024, PDF pp. 26-27).

Dirigenti RAL and PTA alike, on dismissal: "otto mesi per dirigenti con
anzianità di servizio fino a due anni; ulteriori 15 giorni per ogni successivo
anno di anzianità fino a un massimo di altri 4 mesi", a fraction of a year
under six months dropped, six or more counted whole.

Act of 2 March 2026.  Hired 2025: 8 months.  Hired January 2020, 6 years and 2
months: 6 years, 4 more: 10 months.  Hired September 2019, 6 years and 6
months: 7 years, 10 and a half.  Hired 2005: the ceiling, 12.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)


@pytest.mark.census("dirigenza-funzioni-locali-aran")
@pytest.mark.parametrize("role", ["ral", "pta"])
@pytest.mark.parametrize(
    ("hired", "months"),
    [
        (date(2025, 1, 1), "8"),
        (date(2020, 1, 1), "10"),
        (date(2019, 9, 1), "10.5"),
        (date(2005, 1, 1), "12"),
    ],
    ids=["first-two-years", "six-years", "six-and-a-half", "ceiling"],
)
def test_the_months_of_a_dismissed_manager(role: str, hired: date, months: str) -> None:
    """Fifteen days a year over the second, four months at most."""
    worker = Leaver(
        "dirigenza-funzioni-locali-aran", "DIRIGENTE", hired, roles=frozenset({role})
    )

    due = decision(terminate(worker, date(2026, 3, 2)), "notice_indemnity_due")

    assert due.inputs["indemnity_months"] == Decimal(months)
