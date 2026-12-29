"""Chimica: absences at 1/175 of the scheduled hours; the EDR whole.

Art. 20 punto 3: "Le quote relative alle ore normali non lavorate [...]
saranno calcolate in base alla retribuzione oraria ottenuta applicando il
coefficiente orario (1/175)"; art. 8 chiarimento 3: the hours of the
schedule of the day.  Art. 15 B 2 (renewal of 2018, p. 14): the EDR "è
riconosciuto [...] indipendentemente dalle assenze del lavoratore".  D1,
August 2027: minimo and IPO 2480.26, EDR 26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.inputs import AbsenceEvent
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


def _run(*events: AbsenceEvent) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2027, month=8),
            payment_date=date(2027, 8, 27),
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


def test_a_ten_hour_day_deducts_ten_hours() -> None:
    """10 x 2480.26 / 175 = 141.7291: the EDR is not in the quota."""
    event = AbsenceEvent(date(2027, 8, 10), Decimal(10), no_pay_due=False)
    (decision,) = (
        d
        for d in _run(event).decisions
        if d.reason_code == "ccnl_absence_quota_applied"
    )

    assert decision.amount == Decimal("-141.73")
    assert decision.inputs["units"] == Decimal(10)
