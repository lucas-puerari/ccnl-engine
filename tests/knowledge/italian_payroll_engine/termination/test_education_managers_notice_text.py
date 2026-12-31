"""The signed Area V and VII terms do not stand in for ASI's agreement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_ID = "dirigenza-istruzione-ricerca-aran"
pytestmark = pytest.mark.census("dirigenza-istruzione-ricerca-aran")
_ACT = date(2026, 9, 10)
_HIRED = date(2024, 3, 10)


@pytest.mark.parametrize("subsector", ["area_v", "area_vii"])
def test_dismissal_indemnity(subsector: str) -> None:
    """At the first half-year step the entire eight months and 15 days are due."""
    result = terminate(Leaver(_ID, "SECONDA_FASCIA", _HIRED, subsector=subsector), _ACT)
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-09-16"
    assert due.inputs["notice_last_day"] == "2027-05-30"
    # (3846.59 + 1116.55 + 38.47) * 13/12 * (8 + 15/30).
    assert due.amount == Decimal("46056.49")


@pytest.mark.parametrize(
    ("subsector", "code"),
    [(None, "notice_regime_unknown"), ("asi", "notice_rule_missing")],
)
def test_no_inferred_area(subsector: str | None, code: str) -> None:
    """An unstated area or an unverified ASI clause yields no notice amount."""
    result = terminate(Leaver(_ID, "SECONDA_FASCIA", _HIRED, subsector=subsector), _ACT)
    assert code in {issue.code for issue in result.issues}
    assert not [d for d in result.decisions if d.capability == "termination_notice"]
