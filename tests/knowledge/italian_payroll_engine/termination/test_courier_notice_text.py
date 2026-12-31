"""Courier Art. 58 separates the waiting interval from compensable notice."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    DismissalGround,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_WORKER = Leaver(
    "recapito-corrispondenza-fise", "5", date(2025, 9, 1), WorkerCategory.OPERAIO
)
_ACT = date(2026, 3, 10)
pytestmark = pytest.mark.census("recapito-corrispondenza-fise")


@pytest.mark.parametrize(
    ("ground", "last", "amount"),
    [
        (None, "2026-04-14", "1666.40"),
        (DismissalGround.CLOSURE, "2026-03-29", "833.20"),
    ],
    ids=["ordinary", "closure"],
)
def test_dismissal_excludes_waiting_days(
    ground: DismissalGround | None, last: str, amount: str
) -> None:
    """Full month or half month of the 14 annual pays, with no waiting days added."""
    due = decision(terminate(_WORKER, _ACT, ground=ground), "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-03-15"
    assert due.inputs["notice_last_day"] == last
    # (1418.01 + 10.33) * 14/12, times 1 or 15/30.
    assert due.amount == Decimal(amount)


def test_recipient_can_end_resignation_notice_without_payment() -> None:
    """The employer, as recipient, releases the worker without debt on either side."""
    result = terminate(_WORKER, _ACT, TerminationCause.RESIGNATION, early_end=True)
    assert decision(result, "notice_not_owed").amount == 0
