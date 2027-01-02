"""OOSS (UNSIC, CONFSAL) art. 71, I (consolidated text of 26 March 2026, p. 39).

Calendar days: level I, 55 for over 5 and up to 10 years; level VI, 30 over
10 years.  From 10 March 2026 the 55th day is 3 May, the 30th 8 April.
"""

from __future__ import annotations

from datetime import date

import pytest

from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)


@pytest.mark.census("ooss-unsic-confsal")
@pytest.mark.parametrize(
    ("level", "hired", "days", "last_day"),
    [
        ("1", date(2018, 1, 1), "55", "2026-05-03"),
        ("6", date(2014, 1, 1), "30", "2026-04-08"),
    ],
    ids=["level-1-eight-years", "level-6-twelve-years"],
)
def test_the_calendar_days_of_a_dismissal(
    level: str, hired: date, days: str, last_day: str
) -> None:
    """The indemnity in lieu covers the days of the band."""
    worker = Leaver("ooss-unsic-confsal", level, hired)

    due = decision(terminate(worker, date(2026, 3, 10)), "notice_indemnity_due")

    assert due.inputs["notice_days"] == days
    assert due.inputs["notice_last_day"] == last_day
