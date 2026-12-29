"""SMI art. 30, signed 2022 PDF p. 44: exit in probation owes no notice.

Level 3 normally requires notice under art. 96; the probation exception
makes the indemnity EUR 0 for either side when the worker leaves on 10 March.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_no_notice_on_end_during_probation(cause: TerminationCause) -> None:
    """Both parties can leave without notice or its substitute indemnity."""
    result = terminate(
        Leaver("tessile-smi", "3", date(2026, 3, 1), WorkerCategory.OPERAIO),
        date(2026, 3, 10),
        cause,
        probation_until=date(2026, 5, 1),
    )
    assert decision(result, "notice_not_owed_in_probation").amount == 0
