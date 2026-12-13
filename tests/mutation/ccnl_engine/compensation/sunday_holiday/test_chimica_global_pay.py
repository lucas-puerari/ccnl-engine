"""Chimica: Easter and 4 November on the pay of fact, the rest on art. 15 p. 1.

Art. 12: Easter pays "una quota giornaliera della retribuzione globale di
fatto (1/25)"; art. 11 pays the holidays on a Sunday by art. 20 punto 4,
"la retribuzione mensile [...] prevista dal punto 1) dell'art. 15".  An A1
from 1 July 2026: minimo and IPO 3338.48, EAR 190 (art. 15 B 3), and the
elemento perequativo 41 of an employer without a premio.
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


def _decision(month: int, reason: str = "ccnl_clause") -> CalculationDecision:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=False
            ),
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
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == CAPABILITY and d.reason_code == reason
    )
    return decision


def test_easter_counts_the_ear() -> None:
    """Sunday 28 March 2027: (3338.48 + 190 + 41) / 25 = 142.7792."""
    decision = _decision(3)

    assert decision.inputs["monthly"] == Decimal("3338.48")
    assert decision.inputs["monthly_2027-03-28"] == Decimal("3569.48")
    assert decision.amount == Decimal("142.78")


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

    found = [("easter", easter), ("04-25", liberation)]

    assert clause.own_exclusions(found, [easter, liberation]) == {easter: frozenset()}
    assert clause.own_exclusions(found, [liberation]) == {}


def test_the_ex_fourth_november_counts_the_ear() -> None:
    """Art. 13, August 2027: 8/173 of (3428.48 + 190 + 41), the EDR out."""
    decision = _decision(8, "ex_november_fourth")

    assert decision.inputs["monthly"] == Decimal("3659.48")
    assert decision.amount == Decimal("169.22")


def test_the_15_august_leaves_out_the_ear() -> None:
    """Sunday 15 August 2027: 3428.48 / 25 = 137.1392, beside the 4 November."""
    decision = _decision(8)

    assert decision.inputs["monthly"] == Decimal("3428.48")
    assert decision.amount == Decimal("137.14")


def test_the_abrasivi_have_no_easter_quota() -> None:
    """Art. 12, specificità settoriali: 'non trova applicazione' in Abrasivi."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50),
                second_level_premium=False,
                subsector="abrasivi",
            ),
            period_id=PeriodId(year=2027, month=3),
            payment_date=date(2027, 3, 27),
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code="A1",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert not [
        d
        for d in result.decisions
        if d.capability == CAPABILITY and d.reason_code == "ccnl_clause"
    ]
