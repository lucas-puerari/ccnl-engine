"""Gomma Plastica art. 12 c. 5: a fixed amount per night shift besides the 28%.

Level E-F: 11,95 a night shift, 12,53 for the turnisti of 18 or more shifts
a week; the 28% band of the work is paid as before and the amount adds.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import ShiftKind, ShiftWorkEvent

_DAY = date(2026, 3, 19)


def _result(
    event: ShiftWorkEvent | HolidayWorkEvent, roles: frozenset[str] | None
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="gomma-plastica-federazione-gomma-plastica",
            level_code="E",
            opening_state=PeriodState.zero(),
            roles=roles,
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _bands(result: PeriodResult) -> dict[str, object]:
    return {
        str(d.inputs["band_code"]): d.amount
        for d in result.decisions
        if d.reason_code == "ccnl_supplement_applied"
    }


@pytest.mark.parametrize(
    ("roles", "band", "amount"),
    [
        (frozenset(), "GP_TURNO_NOTTURNO_FISSO_E_F", "23.90"),
        (
            frozenset({"turni_18_settimanali"}),
            "GP_TURNO_NOTTURNO_FISSO_E_F_18",
            "25.06",
        ),
    ],
)
def test_the_amount_adds_to_the_night_shift(
    roles: frozenset[str], band: str, amount: str
) -> None:
    """Two shifts: 2 x 11,95 or 2 x 12,53 beside the 28% of the hours."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(16), kind=ShiftKind.NIGHT, shifts=2)
    bands = _bands(_result(event, roles))
    assert bands[band] == Decimal(amount)
    assert "GP_TURNO_NOTTURNO" in bands


def test_the_amount_needs_the_shifts() -> None:
    """A night shift that does not state its shifts is rejected."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT)
    with pytest.raises(InvalidInputError, match="shifts"):
        _result(event, frozenset())


def test_no_added_band_for_other_work() -> None:
    """Holiday work takes its band alone."""
    bands = _bands(_result(HolidayWorkEvent(_DAY, hours=Decimal(8)), frozenset()))
    assert not any(code.startswith("GP_TURNO_NOTTURNO_FISSO") for code in bands)
