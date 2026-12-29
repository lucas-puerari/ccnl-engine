"""2014 signed CCNL art. 86 PDF p. 69 and 2024 arts. 91, 99 pp. 5-6.

A worker who resigns immediately for just cause receives the indemnity
instead of owing it. Wood D operaio, hired January 2024, leaves January
2026: (EUR 1,639.71 + EUR 14.296 first step) x 13/12 = EUR 1,791.84.
The contract does not define the grounds for just cause: caller supplies it.
"""

from datetime import date
from decimal import Decimal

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


def test_just_cause_resignation_receives_notice_indemnity() -> None:
    """The caller's just cause changes the direction of the notice payment."""
    worker = Leaver(
        _ID, "D", date(2024, 1, 1), WorkerCategory.OPERAIO, subsector="legno"
    )
    result = terminate(
        worker, date(2026, 1, 10), TerminationCause.RESIGNATION, just_cause=True
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("1791.84")


def test_stone_resignation_with_and_without_declared_just_cause() -> None:
    """Art. 99 p. 6: stone level 5 has one month; the caller states just cause.

    At EUR 1,718.71 tabular pay, one month plus the thirteenth share is
    EUR 1,861.94. Without just cause it is withheld, not paid to the leaver.
    """
    worker = Leaver(
        _ID, "5", date(2026, 1, 1), WorkerCategory.OPERAIO, subsector="lapidei"
    )
    with_cause = terminate(
        worker, date(2026, 3, 10), TerminationCause.RESIGNATION, just_cause=True
    )
    without = terminate(worker, date(2026, 3, 10), TerminationCause.RESIGNATION)
    assert decision(with_cause, "notice_indemnity_due").amount == Decimal("1861.94")
    assert decision(without, "notice_withheld_from_worker").amount == Decimal("1861.94")
