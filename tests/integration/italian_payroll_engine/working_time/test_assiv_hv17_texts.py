"""Vigilanza ASSIV (CNEL HV17): leave, sickness and premiums of the 2013 text.

CCNL 8 April 2013, ADAPT copy (sha256 c6b3a617...): GPG art. 85 (PDF p.
60-61) 25/23/22 days of ferie by rota; servizi fiduciari art. 19 (p. 115) 22
days on five days, 26 on six; art. 10 (p. 111) the daily quota over 22 or 26;
art. 124 (p. 83) the net pay for 180 days with the INPS indemnity included,
which art. 30 of the servizi fiduciari section applies through art. 125; art.
11 (p. 112) the sixth-day 10%; Titolo III (p. 106) the supplementary hours of
part-time at 38%.

March 2026, servizi fiduciari level D: 1262.86 over 173 = 7.29977 an hour.
Sixth day, 8 h x 10% = 5.8398, 5.84; supplementary, 2 h x 1.38 = 20.1474,
20.15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_SF = "vigilanza-privata-assiv-sf"


def _run(events: tuple[object, ...]) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_SF,
            level_code="D",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=events,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.census("vigilanza-privata-assiv-sf")
def test_the_sixth_day_premium() -> None:
    """Art. 11: 'INDENNITA' SESTO GIORNO DIURNO/NOTTURNO 10%', 8 h x 0.73 = 5.84."""
    event = HolidayWorkEvent(
        date(2026, 3, 14), hours=Decimal(8), kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )
    (decision,) = (
        d
        for d in _run((event,)).decisions
        if d.reason_code == "ccnl_supplement_applied"
    )

    assert (decision.inputs["band_code"], decision.amount) == (
        "SF_SESTO_GIORNO",
        Decimal("5.84"),
    )


@pytest.mark.census("vigilanza-privata-assiv-sf")
def test_the_supplementary_hours_of_part_time() -> None:
    """Titolo III: 'LAVORO SUPPLEMENTARE DIURNO 38% forfettizzato'."""
    event = OvertimeEvent(
        date(2026, 3, 12), hours=Decimal(2), kind=OvertimeKind.SUPPLEMENTARY
    )
    (decision,) = (
        d
        for d in _run((event,)).decisions
        if d.reason_code == "ccnl_overtime_band_applied"
    )

    assert decision.inputs["multiplier"] == Decimal("1.38")
    assert decision.amount == Decimal("20.15")
