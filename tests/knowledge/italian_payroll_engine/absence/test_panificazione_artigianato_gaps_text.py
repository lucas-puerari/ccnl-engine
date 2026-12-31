"""Signed 6 June 2024 artisan bakery agreement, arts. 46 and 58 (pp. 59-60, 68)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "panificazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")


def _sickness(first: date, last: date) -> CalculationDecision:
    """Calculate an artisan bakery sickness episode.

    Returns:
        The sickness decision for the month the episode ends in.
    """
    result = run(
        "regular",
        last.month,
        ccnl=_AGREEMENT,
        employment={"level_code": "A2", "category": WorkerCategory.OPERAIO},
        events=(SicknessEpisode("s", first, last),),
    )
    (decision,) = [item for item in result.decisions if item.capability == "sickness"]
    return decision


def test_waiting_days_at_six_and_seven_days() -> None:
    """Art. 46 p. 59: both events have three payable insured days.

    EUR 1883.17/26 x 3 = EUR 217.29 gross. INPS pays EUR 108.65; employer
    tops up EUR 217.29 less the contribution-equivalent EUR 108.65/.9056.
    Only the seven-day event adds three waiting quotas, EUR 217.29.
    """
    first = date(2026, 3, 2)
    for last, waiting in ((7, "0.00"), (8, "217.29")):
        decision = _sickness(first, date(2026, 3, last))
        assert decision.inputs["carenza_pay"] == Decimal(waiting)
        assert decision.inputs["inps_indemnity"] == Decimal("108.65")
        assert decision.inputs["employer_integration"] == Decimal("97.31")


def test_pay_stops_before_retention() -> None:
    """365 protected days, 455 with disability, but no employer pay on day 181."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    sick = work.sickness_rules
    assert sick is not None
    (window,) = sick.comporto_windows
    assert (window.comporto_days, window.window_months) == (365, 24)
    assert sick.disabled_comporto_days == 455
    first = date(2026, 1, 3)
    # Day 180: 1,926.17/26 = 74.08, less 49.38/0.9056 = 19.55 employer.
    last_paid = _sickness(first, date(2026, 7, 1))
    assert last_paid.inputs["employer_integration"] == Decimal("19.55")
    followed = _sickness(first, date(2026, 7, 2))
    assert followed.amount == last_paid.amount
    assert "index=181:units=1:inps=0:worker=0" in str(followed.inputs["segments"])


def test_confirmed_apprentice_net_cap() -> None:
    """1,903.17 uncapped becomes (1,883.17 + 35.12) x 0.9081/0.9416 = 1,850.04."""
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        hired=date(2021, 1, 1),
        employment={
            "level_code": "A2",
            "category": WorkerCategory.OPERAIO,
            "contract_type": Apprentice(
                62, programme_months=60, training_ends_on=date(2025, 12, 31)
            ),
        },
    )
    assert result.period_gross == Decimal("1850.04")
