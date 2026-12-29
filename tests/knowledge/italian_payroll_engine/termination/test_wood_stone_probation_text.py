"""2014 signed CCNL art. 25 p. 29 and art. 25 bis p. 30.

An exit on 10 March 2026 in the written probation ending 31 March
owes zero calendar days of notice and zero notice indemnity in either sector.
Art. 25 separately sets a half-month settlement for some wood impiegati;
that additional amount is not tested here.
"""

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(("subsector", "level"), [("legno", "D"), ("lapidei", "5")])
def test_no_notice_on_exit_during_probation(subsector: str, level: str) -> None:
    """Both sector articles waive notice at any point in the probation."""
    leaver = Leaver(
        _ID, level, date(2026, 3, 1), WorkerCategory.OPERAIO, subsector=subsector
    )
    result = terminate(
        leaver,
        date(2026, 3, 10),
        probation_until=date(2026, 3, 31),
    )
    assert decision(result, "notice_not_owed_in_probation").amount == 0


@pytest.mark.parametrize(("subsector", "level"), [("legno", "D"), ("lapidei", "5")])
def test_resignation_during_probation_owes_no_notice(
    subsector: str, level: str
) -> None:
    """Art. 25 p. 29 and art. 25 bis p. 30 grant either party immediate exit."""
    leaver = Leaver(
        _ID, level, date(2026, 3, 1), WorkerCategory.OPERAIO, subsector=subsector
    )
    result = terminate(
        leaver,
        date(2026, 3, 10),
        cause=TerminationCause.RESIGNATION,
        probation_until=date(2026, 3, 31),
    )
    assert decision(result, "notice_not_owed_in_probation").amount == 0
