"""Airport operators: June 2025 agreement, arts. G14, G28 and G37."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "trasporto-aereo-assaeroporti"
pytestmark = pytest.mark.census("trasporto-aereo-assaeroporti")


def _injury_on(day: int) -> CalculationDecision:
    """Price the March injury through the stated end day.

    Returns:
        The injury decision for March.
    """
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=3,
        events=(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, day)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return decision


def test_recognized_injury_waiting_and_advance() -> None:
    """G37: (1307.47 + 522.19)/26 x 3 = 211.11 waiting pay."""
    assert _injury_on(12).amount == Decimal("211.11")
    insured = _injury_on(13)
    # INAIL: 1829.66/173 x 40/6 x 14/12 x 60% = 49.35;
    # Round the four days and the three waiting days separately:
    # 281.49 - 211.11 - 49.35 = 21.03.
    assert insured.inputs["indemnity"] == Decimal("49.35")
    assert insured.inputs["indemnity_advanced"] == "yes"
    assert insured.inputs["integration"] == Decimal("21.03")


def test_apprentice_injury_uses_trainee_pay() -> None:
    """G14(8): 80% of 1829.66 = 1463.73; one waiting day is 56.30."""
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 10)),
        ccnl_id=_AGREEMENT,
        month=3,
        contract_type=Apprentice(months_elapsed=0, track="professionalizzante_18m"),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.amount == Decimal("56.30")


def test_hourly_quota() -> None:
    """G28: 1829.66/173 = 10.58; the 70.37 daily quota stays derived."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=3,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("10.58")
