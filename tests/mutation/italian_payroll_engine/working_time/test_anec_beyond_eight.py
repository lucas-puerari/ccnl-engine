"""Esercizi cinematografici art. 60: the ordinary hours past the 8th of a day.

Night 20% up to the 8th hour and 40% beyond; the weekly rest day 80% and
100%; the festività of art. 61 55% and 65%.  The hours beyond the 8th are
an event of service ``beyond_8``; an event without a service keeps the
band up to the 8th hour.  Level 3, November 2026: hourly base 1,405.55 /
173 = 8.124566; two night hours 2 x 8.124566 x 20% = 3.25, at 40% 6.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import HolidayWorkEvent, NightShiftEvent
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.working_time.inputs import HolidayWorkKind


def _decision(event: NightShiftEvent | HolidayWorkEvent) -> tuple[str, Decimal | None]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 11),
            payment_date=date(2026, 11, 27),
            employment=Employment(
                ccnl_id="esercizi-cinematografici-anec",
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability in {"night_work", "holiday_work"} and "band_code" in d.inputs
    )
    return str(decision.inputs["band_code"]), decision.amount


@pytest.mark.census("esercizi-cinematografici-anec")
@pytest.mark.parametrize(
    ("service", "band", "amount"),
    [(None, "U_NIGHT_0", "3.25"), ("beyond_8", "U_NIGHT_BEYOND_8", "6.50")],
)
def test_night_hours_beyond_the_eighth(
    service: str | None, band: str, amount: str
) -> None:
    """Two night hours: 20% up to the 8th, 40% beyond."""
    event = NightShiftEvent(date(2026, 11, 10), hours=Decimal(2), service=service)
    assert _decision(event) == (band, Decimal(amount))


@pytest.mark.census("esercizi-cinematografici-anec")
@pytest.mark.parametrize(
    ("kind", "band"),
    [
        (HolidayWorkKind.REST_DAY, "U_REST_DAY_BEYOND_8"),
        (HolidayWorkKind.HOLIDAY, "U_HOLIDAY_BEYOND_8"),
    ],
)
def test_festive_hours_beyond_the_eighth(kind: HolidayWorkKind, band: str) -> None:
    """The rest day and the festività take their band beyond the 8th hour."""
    event = HolidayWorkEvent(
        date(2026, 11, 8), hours=Decimal(2), kind=kind, service="beyond_8"
    )
    assert _decision(event)[0] == band
