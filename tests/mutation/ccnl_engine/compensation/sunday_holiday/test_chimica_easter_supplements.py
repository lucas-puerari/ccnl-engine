"""Chimica art. 12: the Easter quota counts the night and shift supplements.

"Nella ricorrenza pasquale [...] verrà corrisposto a tutti i lavoratori
l'importo di una quota giornaliera della retribuzione globale di fatto
(1/25)": the night and shift supplements of the month are part of it on the
worker-favourable reading (maintainer decision of 2026-12-07); the holiday
work is not, nor do the other holidays of art. 11 count them.  A D1 of an
employer without a premio: 2420.26 from 1 July 2026 and the elemento
perequativo 31.00, 2451.26 a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.balance.models import PeriodState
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
from ccnl_engine.working_time.inputs import (
    HolidayWorkEvent,
    NightShiftEvent,
    ShiftKind,
    ShiftWorkEvent,
)

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationDecision

_EVENT = HolidayWorkEvent | NightShiftEvent | ShiftWorkEvent


def _run(month: int, *events: _EVENT) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=False
            ),
            period_id=PeriodId(year=2027, month=month),
            payment_date=date(2027, month, 27),
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code="D1",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _holiday(result: PeriodResult) -> CalculationDecision:
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == CAPABILITY and d.reason_code == "ccnl_clause"
    )
    return decision


def test_easter_adds_the_stated_supplements() -> None:
    """Sunday 28 March 2027: (2451.26 + 40 + 10) / 25 = 100.0504.

    The 30.00 of the holiday work stays out.
    """
    result = _run(
        3,
        ShiftWorkEvent(date(2027, 3, 10), supplement_amount=Decimal(40)),
        NightShiftEvent(date(2027, 3, 11), supplement_amount=Decimal(10)),
        HolidayWorkEvent(date(2027, 3, 14), supplement_amount=Decimal(30)),
    )
    decision = _holiday(result)

    assert decision.inputs["supplements"] == Decimal(50)
    assert decision.inputs["monthly_2027-03-28"] == Decimal("2501.26")
    assert decision.amount == Decimal("100.05")


def test_easter_adds_the_supplements_of_the_bands() -> None:
    """A night shift of 8 hours: the 34% and the 13.50 in cifra both count."""
    event = ShiftWorkEvent(
        date(2027, 3, 10), hours=Decimal(8), kind=ShiftKind.NIGHT, shifts=1
    )
    result = _run(3, event)
    bands = sum(
        (
            d.amount or Decimal(0)
            for d in result.decisions
            if d.reason_code == "ccnl_supplement_applied"
        ),
        Decimal(0),
    )
    decision = _holiday(result)

    assert bands > Decimal("13.50")
    assert decision.inputs["supplements"] == bands
    expected = ((Decimal("2451.26") + bands) / 25).quantize(Decimal("0.01"))
    assert decision.amount == expected


def test_easter_without_supplements_is_the_monthly_pay() -> None:
    """No night nor shift work: 2451.26 / 25 = 98.05."""
    decision = _holiday(_run(3))

    assert decision.inputs["supplements"] == Decimal(0)
    assert decision.amount == Decimal("98.05")


def test_the_25_april_leaves_the_supplements_out() -> None:
    """Sunday 25 April 2027, art. 11: 2420.26 / 25 = 96.8104, shift or not."""
    decision = _holiday(
        _run(4, ShiftWorkEvent(date(2027, 4, 10), supplement_amount=Decimal(40)))
    )

    assert "supplements" not in decision.inputs
    assert decision.amount == Decimal("96.81")
