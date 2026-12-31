"""Railway CCNL of 22 May 2025, arts. 31, 32 and 68 (PDF pp. 83, 85, 118)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import PeriodState, WorkerCategory
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "trasporto-ferroviario-agens"
pytestmark = pytest.mark.census("trasporto-ferroviario-agens")


@pytest.mark.parametrize(("stay", "pay"), [(20, "0.00"), (21, "311.60")])
def test_only_a_stay_longer_than_twenty_days_preserves_protection(
    stay: int, pay: str
) -> None:
    """Prior 365 sickness days: 20 leaves no room; 21 frees the entire stay.

    This is a separate five-day illness, not a long illness extension. C2,
    March 2026: 2025.40 / 26 x 5 x 80% = 311.60 (no INPS coverage).
    """
    prior = SicknessEpisode(
        "prior",
        date(2025, 3, 1),
        date(2026, 2, 28),
        hospital_stays=((date(2025, 7, 1), date(2025, 7, stay)),),
    )
    opening = PeriodState.zero()
    opening = replace(
        opening, accrual=replace(opening.accrual, sickness_episodes=(prior,))
    )
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        events=(
            SicknessEpisode(
                "current", date(2026, 3, 2), date(2026, 3, 6), hospital_stays=()
            ),
        ),
        employment={"level_code": "C2", "category": WorkerCategory.IMPIEGATO},
        opening=opening,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["inps_cover"] == "false"
    assert decision.amount == Decimal(pay)


def test_hourly_deduction() -> None:
    """Art. 68(6), no additional elements: 2025.40/160 = 12.66."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="C2",
        month=3,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("12.66")


@pytest.mark.parametrize(
    ("history", "waiting", "top_up", "total"),
    [(None, "233.70", "12.64", "305.41"), (Decimal(2340), "298.31", "34.17", "391.55")],
)
def test_injury_uses_the_average_or_reports_the_fallback(
    history: Decimal | None, waiting: str, top_up: str, total: str
) -> None:
    """Three quotas at 77.90 or 2340/26/0.9051; offset 59.07/0.9051.

    INAIL of 59.07 is advanced in both cases. Statutory-only employer pay
    previously was 140.22 for the three waiting days.
    """
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="C2",
        month=3,
        events=(
            WorkInjuryEvent(
                date(2026, 3, 9),
                date(2026, 3, 13),
                prior_average_net_monthly_pay=history,
            ),
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.reason_code == "ccnl_treatment_applied"
    assert decision.amount == Decimal(total)
    assert decision.inputs["carenza"] == Decimal(waiting)
    assert decision.inputs["integration"] == Decimal(top_up)
    assert decision.inputs["indemnity"] == Decimal("59.07")
    assert decision.inputs["indemnity_advanced"] == "yes"
    notices = [i for i in result.issues if i.code == "injury_prior_net_pay_fallback"]
    assert len(notices) == int(history is None)
    assert all(not issue.blocks for issue in notices)
