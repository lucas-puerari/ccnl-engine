"""Signed ABI coordinated CCNL, art. 41 cc. 3-4, PDF p. 112.

Either party can end probation without notice. A worker ending it on 10 March
receives pay until 10 March; an employer ending it owes pay until month-end.
The latter wage continuation is not computed by the notice decision.
"""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.ccnl_engine.termination.builders import Leaver, decision, terminate

pytestmark = pytest.mark.census("bancari-abi")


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
