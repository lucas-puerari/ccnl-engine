"""Industria turistica: the hotels move level D2 to D1 after 24 months.

CCNL of 14 November 2016, art. 154, note (PDF p. 151): the staff hired after the
agreement on the classification "passerà automaticamente dall'area D-D2 (ex
livello 7°) all'area superiore D-D1 (ex livello 6S) dopo 24 mesi dall'assunzione
all'interno dei quali si effettuerà un adeguato programma di formazione
professionale".

Circular of 16 January 2025, p. 1, from May 2026: D1 1,539.69 and D2 1,422.88,
116.81 a month more.  Hired on 2 September 2024, the 24 months end on 2 September
2026; hired on 2 October 2024, a month later.
"""

from __future__ import annotations

from datetime import date

import pytest

from tests.knowledge.italian_payroll_engine.federturismo_cases import run

pytestmark = pytest.mark.census("industria-turistica-federturismo")


@pytest.mark.parametrize(
    ("level", "hired", "noticed"),
    [
        ("D2", date(2024, 9, 2), True),
        ("D2", date(2024, 10, 2), False),
        ("D1", date(2020, 1, 1), False),
    ],
    ids=["months-ended", "a-month-short", "level-d1"],
)
def test_the_passage_is_noticed(level: str, hired: date, *, noticed: bool) -> None:
    """The run says what the higher level adds and keeps the stated one."""
    result = run(9, hired=hired, employment={"level_code": level})
    found = [i.message for i in result.issues if i.code == "level_passage_reached"]
    assert [("D1" in m, "116.81" in m) for m in found] == [(True, True)] * noticed
