"""Logistica art. 12 c. 4: Sunday work with compensatory rest, 20% and 50%.

Testo unico of 25 September 2025, p. 38: "lavoro domenicale con riposo
compensativo (escluso il personale viaggiante) a) diurno: maggiorazione 20%
b) notturno: maggiorazione 50%", on the hourly base of the retribuzione
globale (monthly pay over 168).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.event_kinds import HolidayWorkKind


def _supplement(kind: HolidayWorkKind) -> tuple[Decimal, Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="logistica-trasporto-confetra",
            roles=frozenset(),
            level_code="3S",
            opening_state=PeriodState.zero(),
            events=(HolidayWorkEvent(date(2026, 3, 22), hours=Decimal(8), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = (
        d for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    )
    assert decision.amount is not None
    return decision.amount, result.period_gross


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("kind", "rate"),
    [(HolidayWorkKind.SUNDAY, "0.20"), (HolidayWorkKind.NIGHT_SUNDAY, "0.50")],
)
def test_sunday_work_with_compensatory_rest(kind: HolidayWorkKind, rate: str) -> None:
    """Eight hours on Sunday 22 March 2026: the premium on the hourly base only.

    3S: 2,000.37 a month over 168, the EDR left out of the hourly base ("non
    avrà incidenza su alcun istituto contrattuale").
    """
    amount, _ = _supplement(kind)
    expected = Decimal(8) * Decimal("2000.37") / 168 * Decimal(rate)
    assert amount == expected.quantize(Decimal("0.01"))
