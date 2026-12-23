"""Telecomunicazioni art. 30 c. 11: the overtime table.

Coordinated text of the CCNL of 11 November 2025, PDF p. 82, on the hourly
quota of minimo, superminimi, seniority and contingenza.  Workers on "turni
avvicendati" and "restante personale": "diurno prime due ore" 25% and 25%, "ore
successive nella stessa giornata" 30% and 30%, "festivo" 55% and 55%, "festivo
con riposo compensativo" 35% and 35%, "notturno prime due ore" 40% and 50%,
"notturno ore successive" 45% and 50%, "notturno festivo" 65% and 75%,
"notturno festivo con riposo compensativo" 50% and 55%.

Level C2, March 2026, 2,056.60 a month over 173: 11.8879 an hour, 47.5514 for
four.  By day two hours at 1.25 and two at 1.30: 60.63.  At night on shifts two
at 1.40 and two at 1.45: 67.76.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_K = OvertimeKind
_THURSDAY = date(2026, 3, 12)
_SUNDAY = date(2026, 3, 8)


def _paid(*events: OvertimeEvent) -> list[Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="telecomunicazioni-asstel",
            level_code="C2",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return [i.amount for i in result.pay_items if "_evt" in i.item_id]


def _hours(
    kind: OvertimeKind, *, hours: int = 4, shifts: bool | None = None
) -> OvertimeEvent:
    day = _SUNDAY if kind in {_K.SUNDAY, _K.NIGHT_SUNDAY} else _THURSDAY
    return OvertimeEvent(day, Decimal(hours), kind=kind, in_periodic_shift=shifts)


@pytest.mark.parametrize(
    ("events", "paid"),
    [
        ((_hours(_K.WEEKDAY, hours=2),), ["29.72"]),
        ((_hours(_K.WEEKDAY),), ["60.63"]),
        (
            (_hours(_K.WEEKDAY, hours=2), _hours(_K.WEEKDAY, hours=2)),
            ["29.72", "30.91"],
        ),
        ((_hours(_K.HOLIDAY),), ["73.70"]),
        ((_hours(_K.REST_DAY),), ["73.70"]),
        ((_hours(_K.SUNDAY),), ["64.19"]),
        ((_hours(_K.NIGHT),), ["71.33"]),
        ((_hours(_K.NIGHT, shifts=True),), ["67.76"]),
        ((_hours(_K.NIGHT_HOLIDAY),), ["83.22"]),
        ((_hours(_K.NIGHT_HOLIDAY, shifts=True),), ["78.46"]),
        ((_hours(_K.NIGHT_SUNDAY),), ["73.70"]),
        ((_hours(_K.NIGHT_SUNDAY, shifts=True),), ["71.33"]),
    ],
    ids=[
        "day-first-two",
        "day",
        "day-after-two-earlier",
        "holiday",
        "rest-day",
        "sunday-with-rest",
        "night",
        "night-shifts",
        "night-holiday",
        "night-holiday-shifts",
        "night-sunday-with-rest",
        "night-sunday-with-rest-shifts",
    ],
)
def test_four_overtime_hours(
    events: tuple[OvertimeEvent, ...], paid: list[str]
) -> None:
    """Each row of the table, by the kind of the hours and the shifts."""
    assert _paid(*events) == [Decimal(p) for p in paid]
