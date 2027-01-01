"""Cooperative sociali art. 54 and 56: night work and the rotating shift.

D2, March 2026, a new hire with no seniority: minimo 1,727.83 over 165 =
10.47170 an hour.  Art. 54.1: EUR 12.39 a night beyond four hours, EUR
6.20 beyond two up to four; the night-only custody staff 10% of the gross
hourly pay.  Art. 56: 10% of the quota oraria lorda, read on the whole
monthly pay: 8 hours 8 * 1.047170 = 8.38; with the 77.47 of the role
reperibilita_struttura (1,727.83 + 77.47) / 165 = 10.94121, 8 hours 8.75.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import (
    NightShiftEvent,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _amounts(
    *events: NightShiftEvent | ShiftWorkEvent, roles: frozenset[str] = frozenset()
) -> list[tuple[str, Decimal | None]]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="cooperative-sociali",
            level_code="D2",
            opening_state=PeriodState.zero(),
            roles=roles,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return [
        (d.capability, d.amount)
        for d in result.decisions
        if d.capability in {"night_work", "shift_work"}
    ]


@pytest.mark.census("cooperative-sociali")
def test_nights_are_paid_by_their_length() -> None:
    """Two long nights 2 * 12.39 = 24.78, one short night 6.20."""
    assert _amounts(
        NightShiftEvent(date(2026, 3, 3), shifts=2, service="oltre_4_ore"),
        NightShiftEvent(date(2026, 3, 4), shifts=1, service="da_2_a_4_ore"),
    ) == [("night_work", Decimal("24.78")), ("night_work", Decimal("6.20"))]


@pytest.mark.census("cooperative-sociali")
def test_custody_and_shift_hours_take_ten_percent_of_the_hourly_pay() -> None:
    """8 custody hours and 8 shift hours: 8.38 each."""
    assert _amounts(
        NightShiftEvent(
            date(2026, 3, 3), hours=Decimal(8), service="custodia_notturna"
        ),
        ShiftWorkEvent(date(2026, 3, 8), hours=Decimal(8), kind=ShiftKind.NIGHT),
    ) == [("night_work", Decimal("8.38")), ("shift_work", Decimal("8.38"))]


def test_the_fixed_allowances_enter_the_hourly_pay() -> None:
    """With the 77.47 of the role the same hours pay 8.75 each."""
    assert _amounts(
        NightShiftEvent(
            date(2026, 3, 3), hours=Decimal(8), service="custodia_notturna"
        ),
        ShiftWorkEvent(date(2026, 3, 8), hours=Decimal(8), kind=ShiftKind.NIGHT),
        roles=frozenset({"reperibilita_struttura"}),
    ) == [("night_work", Decimal("8.75")), ("shift_work", Decimal("8.75"))]
