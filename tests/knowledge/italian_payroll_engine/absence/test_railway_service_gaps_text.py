"""Railway CCNL of 22 May 2025, arts. 31, 32, 68 and 72 (PDF pp. 83, 85, 118, 122).

Level D3 in March 2026, "Operatore Specializzato Manutenzione Rotabili 104,21":
1,897.82 + 104.21 = 2,002.03, that is 77.00 a day (1/26) and 12.51 an hour (1/160).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import PeriodState, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "trasporto-ferroviario-agens"
pytestmark = pytest.mark.census("trasporto-ferroviario-agens")
_WORKER = {
    "level_code": "D3",
    "category": WorkerCategory.IMPIEGATO,
    "roles": frozenset({"rolling_stock_operator"}),
}


@pytest.mark.parametrize(("stay", "pay"), [(20, "0.00"), (21, "308.01")])
def test_only_a_stay_longer_than_twenty_days_preserves_protection(
    stay: int, pay: str
) -> None:
    """Prior 365 sickness days: 20 leaves no room; 21 frees the entire stay.

    This is a separate five-day illness, not a long illness extension. D3,
    March 2026: 2002.03 / 26 x 5 = 385.01, x 80% = 308.01 (no INPS coverage).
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
        employment=_WORKER,
        opening=opening,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["inps_cover"] == "false"
    assert decision.amount == Decimal(pay)


def test_hourly_deduction() -> None:
    """Art. 68(6): 2002.03/160 = 12.51."""
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        employment=_WORKER,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("12.51")


@pytest.mark.parametrize(
    ("history", "waiting", "top_up", "total"),
    [(None, "231.00", "12.49", "301.88"), (Decimal(2340), "298.31", "34.92", "391.62")],
)
def test_injury_uses_the_average_or_reports_the_fallback(
    history: Decimal | None, waiting: str, top_up: str, total: str
) -> None:
    """Three quotas at 77.00 or 2340/26/0.9051; offset 58.39/0.9051.

    INAIL is 2002.03 x 14 / 12 / 24 x 60% = 58.39, advanced in both cases.
    """
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        employment=_WORKER,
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
    assert decision.inputs["indemnity"] == Decimal("58.39")
    assert decision.inputs["indemnity_advanced"] == "yes"
    notices = [i for i in result.issues if i.code == "injury_prior_net_pay_fallback"]
    assert len(notices) == int(history is None)
    assert all(not issue.blocks for issue in notices)
