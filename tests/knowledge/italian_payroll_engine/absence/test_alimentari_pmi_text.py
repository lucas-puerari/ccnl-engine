"""Confapi food industry, signed March 2026 text, arts. 36, 37 and 45."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "alimentari-pmi-unionalimentari"
pytestmark = pytest.mark.census("alimentari-pmi-unionalimentari")


def _injury(level: str, subsector: str | None = None) -> CalculationDecision:
    """Price a recognized injury after a documented end of probation.

    Returns:
        The July injury decision for the selected worker.
    """
    result = commercio_run(
        WorkInjuryEvent(date(2026, 7, 6), date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code=level,
        month=7,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), probation_until=date(2026, 1, 31)
        ),
        employer=EmployerProfile(
            headcount=Headcount(20), subsector=subsector, second_level_premium=False
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return decision


def test_net_injury_and_advance() -> None:
    """(1746.87 + 525.02 + 10.33)/26 x 3 = 263.33 waiting, excluding EGR."""
    injury = _injury("4")
    assert injury.inputs["carenza"] == Decimal("263.33")
    # 2282.22/173 x 40/6 x 14/12 x 60% = 61.56 on payroll.
    # The 87.78 daily gross target less about 68.01 of grossed INAIL leaves 19.77.
    assert injury.inputs["indemnity"] == Decimal("61.56")
    assert injury.inputs["indemnity_advanced"] == "yes"
    assert injury.inputs["integration"] == Decimal("19.77")


def test_bakery_injury() -> None:
    """Art. 36: statutory 60% waiting and no contractual wage top-up."""
    injury = _injury("P3B", "panificazione_industriale")
    # 2027.25/26 x 3 x 60% = 140.35; 2027.25/173 x 40/6 x 14/12 x .6 = 54.68.
    assert injury.inputs["carenza"] == Decimal("140.35")
    assert injury.inputs["indemnity"] == Decimal("54.68")
    assert injury.inputs["indemnity_advanced"] == "yes"
    assert injury.inputs["integration"] == Decimal(0)


def test_unworked_hours() -> None:
    """Art. 45(b): 2282.22 x 8/173 = 105.54, including EDR, excluding EGR."""
    day = date(2026, 7, 7)
    opts = EmployerProfile(headcount=Headcount(20), second_level_premium=False)
    actual = regular_period(
        ccnl_id=_AGREEMENT,
        month=7,
        employer=opts,
        events=(AbsenceEvent(day, Decimal(8)),),
    )
    assert actual.unpaid_absence_deduction == Decimal("105.54")
    with pytest.raises(MissingRuleError, match="status derived"):
        regular_period(
            ccnl_id=_AGREEMENT,
            month=7,
            employer=opts,
            events=(AbsenceEvent(day, Decimal(8), working_days=1),),
        )
