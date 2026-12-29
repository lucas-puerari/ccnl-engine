"""Hand oracle: the night allowance, trasferta and overtime of the Vigilanza ASSIV.

CCNL 2013-2015, art. 108: a daily night allowance by the service, 5.61 in
the zona stradale and trasporto-scorta valori, 4.18 in the piantonamento
fisso, sala conta and centrale operativa; 2 nights x 5.61 = 11.22, 3 nights
x 4.18 = 12.54.  Art. 100: a trasferta pays 30% of the daily normale
retribuzione, the monthly over 26 (art. 115).  Level 4, March 2026:
1,418.88 x 0.30 / 26 = 425.664 / 26 = 16.37 a day.  Art. 116: overtime on
a weekday (at night too) 30%, on the weekly rest day 35%, on a holiday 40%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.inputs import NightShiftEvent
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

_DAY = date(2026, 3, 10)
_SLUG = "vigilanza-privata-assiv"
_LEVEL = (_SLUG, "4")


@pytest.mark.census("vigilanza-privata-assiv")
@pytest.mark.parametrize(
    ("service", "nights", "amount"),
    [("road_zone_escort", 2, "11.22"), ("fixed_watch_count_room", 3, "12.54")],
)
def test_each_night_pays_the_allowance_of_its_service(
    service: str, nights: int, amount: str
) -> None:
    """The allowance is daily: the nights times the amount of the service."""
    event = NightShiftEvent(_DAY, hours=Decimal(8), shifts=nights, service=service)
    result = _run(event, ccnl=_LEVEL)
    (decision,) = (d for d in result.decisions if d.capability == "night_work")
    assert decision.amount == Decimal(amount)


@pytest.mark.census("vigilanza-privata-assiv")
def test_a_day_of_trasferta_pays_thirty_percent_of_the_daily_pay() -> None:
    """30% of the monthly normale retribuzione over 26."""
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        tfr_base="none",
    )
    result = _run(event, ccnl=_LEVEL)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["daily_amount"] == Decimal("16.37")


@pytest.mark.census("vigilanza-privata-assiv")
@pytest.mark.parametrize(
    ("kind", "code", "multiplier"),
    [
        (OvertimeKind.WEEKDAY, "OT_DIURNO", "1.30"),
        (OvertimeKind.NIGHT, "OT_DIURNO", "1.30"),
        (OvertimeKind.REST_DAY, "OT_RIPOSO", "1.35"),
        (OvertimeKind.HOLIDAY, "OT_FESTIVO", "1.40"),
    ],
)
def test_overtime_takes_the_band_of_art_116(
    kind: OvertimeKind, code: str, multiplier: str
) -> None:
    """Weekday and night 30%, rest day 35%, holiday 40%."""
    event = OvertimeEvent(_DAY, Decimal(2), Decimal("8.00"), None, kind)
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(load_ccnl(_SLUG), 2026))
    assert rate.band is not None
    assert rate.band.code == code
    assert rate.multiplier == Decimal(multiplier)
