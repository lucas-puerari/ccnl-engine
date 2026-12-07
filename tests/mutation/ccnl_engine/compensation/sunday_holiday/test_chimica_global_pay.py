"""Chimica: Easter on the global pay, the other Sunday holidays on art. 15 p. 1.

Art. 12: Easter pays "una quota giornaliera della retribuzione globale di
fatto (1/25)"; art. 11 pays the holidays on a Sunday by art. 20 punto 4,
"la retribuzione mensile [...] prevista dal punto 1) dell'art. 15".  An A1
from 1 July 2026: minimo and IPO 3338.48, EAR 190 (art. 15 B 3).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.compensation.sunday_holiday.models import SundayHolidayPay
from ccnl_engine.compensation.sunday_holiday.services import CAPABILITY
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationDecision


def _decision(month: int) -> CalculationDecision:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2027, month=month),
            payment_date=date(2027, month, 27),
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code="A1",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (decision,) = (d for d in result.decisions if d.capability == CAPABILITY)
    return decision


def test_easter_counts_the_ear() -> None:
    """Sunday 28 March 2027: (3338.48 + 190) / 25 = 141.1392."""
    decision = _decision(3)

    assert decision.inputs["monthly"] == Decimal("3338.48")
    assert decision.inputs["monthly_2027-03-28"] == Decimal("3528.48")
    assert decision.amount == Decimal("141.14")


def test_the_25_april_leaves_out_the_ear() -> None:
    """Sunday 25 April 2027: 3338.48 / 25 = 133.5392."""
    decision = _decision(4)

    assert decision.inputs["monthly"] == Decimal("3338.48")
    assert not any(str(k).startswith("monthly_") for k in decision.inputs)
    assert decision.amount == Decimal("133.54")


def test_only_the_days_of_a_listed_code_leave_out_their_own() -> None:
    """The codes of day_excluded pick their days; the others keep excluded."""
    clause = SundayHolidayPay.model_validate({
        "holidays": ["easter", "04-25"],
        "excluded": ["EAR"],
        "day_excluded": {"easter": []},
        "provenance": {"status": "assumed"},
    })
    easter, liberation = date(2038, 4, 25), date(2027, 4, 25)

    own = clause.own_exclusions([("easter", easter), ("04-25", liberation)])

    assert own == {easter: frozenset()}
