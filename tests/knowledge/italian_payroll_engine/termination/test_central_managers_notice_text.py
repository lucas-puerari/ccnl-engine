"""Area I and VI terms apply only to employers that state their legacy area."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_ID = "dirigenza-funzioni-centrali-aran"
_ACT = date(2026, 3, 10)
_HIRED = date(2023, 9, 10)


@pytest.mark.parametrize("subsector", ["area_i", "area_vi"])
def test_dismissal_indemnity(subsector: str) -> None:
    """At 30 months: eight months plus 15 days, all unworked from March 16."""
    result = terminate(Leaver(_ID, "SECONDA_FASCIA", _HIRED, subsector=subsector), _ACT)
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == "2026-11-30"
    # (3846.60 + 1116.55 + 38.47) * 13/12 * (8 + 15/30).
    assert due.amount == Decimal("46056.58")


def test_ask_for_the_employer_area() -> None:
    """No area means no calculation, even when two sourced tables match."""
    result = terminate(Leaver(_ID, "SECONDA_FASCIA", _HIRED), _ACT)
    assert "notice_regime_unknown" in {issue.code for issue in result.issues}
    assert not [d for d in result.decisions if d.capability == "termination_notice"]
