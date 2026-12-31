"""Fiavet arts. 45-46, 49, 189, RSU and safety annexes, renewal art. 8."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("reason", "hours", "otherwise"),
    [
        pytest.param("anti_violence_assembly", 1, "9.54", id="anti-violence"),
        pytest.param("union_assembly", 3, "28.62", id="union-assembly"),
        pytest.param("dismissal_job_search", 2, "19.08", id="job-search"),
        pytest.param("union_rsu", 8, "63.10", id="rsu"),
        pytest.param("union_rsa", 8, "63.10", id="rsa"),
        pytest.param("union_committee", 2, "19.08", id="union-committee"),
        pytest.param("safety_representative_functions", 2, "19.08", id="functions"),
        pytest.param("safety_representative_over_15", 3, "28.62", id="over-15"),
        pytest.param("safety_representative_up_to_15", 4, "38.16", id="up-to-15"),
        pytest.param("safety_representative_training", 8, "63.10", id="training"),
    ],
)
def test_approved_hours_keep_ordinary_pay(
    reason: str, hours: int, otherwise: str
) -> None:
    """Keep EUR 1640.69: partial hours divide by 172, a full day by 26."""
    day = date(2026, 3, 10)
    event = AbsenceEvent(day, Decimal(hours), reason=reason)
    approved = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        events=(event,),
        employment={"roles": frozenset({f"approved_{reason}"})},
    )
    unapproved = run(
        "regular", 3, ccnl=_AGREEMENT, events=(AbsenceEvent(day, Decimal(hours)),)
    )
    assert approved.period_gross == Decimal("1640.69")
    assert approved.unpaid_absence_deduction == 0
    assert unapproved.unpaid_absence_deduction == Decimal(otherwise)
