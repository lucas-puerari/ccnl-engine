"""Chimica art. 9 H: the amount in cifra of each night-shift hour.

"Per il lavoro effettuato in turno notturno [...] sarà corrisposto un
importo in cifra, rapportato ad 8 ore [...] di 13,50 euro" (renewal of
2018, p. 16), 15,50 from 1/7/2027 (renewal of 2025, p. 47).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import ShiftKind, ShiftWorkEvent


def _run(month: tuple[int, int], *events: ShiftWorkEvent) -> PeriodResult:
    year, number = month
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=year, month=number),
            payment_date=date(year, number, 27),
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


def _bands(result: PeriodResult) -> dict[str, Decimal | None]:
    return {
        str(d.inputs["band_code"]): d.amount
        for d in result.decisions
        if d.reason_code == "ccnl_supplement_applied"
    }


@pytest.mark.census("chimica-farmaceutica-federchimica")
@pytest.mark.parametrize(
    ("month", "hours", "amount"),
    [
        ((2026, 3), "8", "13.50"),  # 8 x 13.50 / 8
        ((2026, 3), "6", "10.13"),  # 6 x 1.6875 = 10.125
        ((2027, 8), "8", "15.50"),  # 8 x 15.50 / 8
        ((2027, 8), "16", "31.00"),
    ],
)
def test_the_amount_adds_to_the_34_percent(
    month: tuple[int, int], hours: str, amount: str
) -> None:
    """The amount per 8 hours, pro rata of the hours, besides the 34% band."""
    year, number = month
    event = ShiftWorkEvent(
        date(year, number, 10), hours=Decimal(hours), kind=ShiftKind.NIGHT, shifts=1
    )
    bands = _bands(_run(month, event))
    assert bands["CHIM_TURNO_NOTTURNO_CIFRA"] == Decimal(amount)
    assert "CHIM_TURNO_NOTTURNO" in bands
