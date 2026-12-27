"""Signed ABI coordinated CCNL, art. 41 cc. 3-4, PDF p. 112.

Either party can end probation without notice. A worker ending it on 10 March
receives pay until 10 March; an employer ending it owes pay until month-end.
The latter wage continuation is not computed by the notice decision.
"""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.period.inputs import DismissalGround
from ccnl_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.ccnl_engine.termination.builders import Leaver, decision, terminate

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("level", "years", "months", "days"),
    [
        ("QD1", 4, 5, 0),
        ("QD1", 7, 6, 0),
        ("QD2", 11, 7, 0),
        ("QD4", 16, 8, 0),
        ("3A1", 4, 3, 0),
        ("3A1", 7, 4, 0),
        ("3A4", 11, 5, 0),
        ("3A4", 16, 6, 0),
        ("1e2A", 4, 2, 0),
        ("1e2A", 7, 2, 8),
        ("1e2A", 11, 3, 0),
        ("1e2A", 16, 4, 0),
    ],
)
def test_employer_notice_by_area_and_service(
    level: str, years: int, months: int, days: int
) -> None:
    """Signed art. 86 c and annex 6 point 3, PDF p. 304, calendar months."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(
        level,
        TerminationCause.DISMISSAL,
        years * 12,
        WorkerCategory.QUADRO if level.startswith("QD") else WorkerCategory.IMPIEGATO,
        ground=DismissalGround.JUSTIFIED_REASON,
    )
    assert band is not None
    assert (band.months, band.days) == (months, days)


@pytest.mark.parametrize("level", ["QD1", "3A1", "1e2A"])
def test_one_calendar_month_of_resignation_notice(level: str) -> None:
    """Art. 88 c. 1, signed p. 217: one month for each area, zero days."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, TerminationCause.RESIGNATION, 48)
    assert band is not None
    assert band.months == 1
    assert band.days == 0


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_no_notice_on_end_during_probation(cause: TerminationCause) -> None:
    """Art. 41 c. 3: both causes owe zero notice in probation."""
    result = terminate(
        Leaver("bancari-abi", "3A1", date(2026, 3, 1), WorkerCategory.IMPIEGATO),
        date(2026, 3, 10),
        cause,
        probation_until=date(2026, 5, 31),
    )
    assert decision(result, "notice_not_owed_in_probation").amount == 0
