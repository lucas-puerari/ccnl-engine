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

Time bank (p. 83): "la maggiorazione onnicomprensiva pari al 50% di quella
prevista per il lavoro straordinario": by day half of 13.0766 (two hours at 25%
and two at 30%), 6.54, on a holiday half of 26.1533, 13.08.

Multi-week schedule (art. 26 c. 3, p. 73): "Per le prestazioni eventualmente
eccedenti le 45 ore settimanali [...] del 15%": two hours are 3.57, four 7.13.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_K = OvertimeKind
_THURSDAY = date(2026, 3, 12)
_SUNDAY = date(2026, 3, 8)


def _result(*events: OvertimeEvent, level: str = "C2") -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="telecomunicazioni-asstel",
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(*events: OvertimeEvent, level: str = "C2") -> list[Decimal]:
    items = _result(*events, level=level).pay_items
    return [i.amount for i in items if "_evt" in i.item_id]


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


def test_supplementary_hours_take_the_same_table() -> None:
    """C. 2: past a company week of 38 hours, two up to 40 and two beyond."""
    event = OvertimeEvent(_THURSDAY, Decimal(4), weekly_hours_before=Decimal(38))

    assert _paid(event) == [Decimal("60.63")]


@pytest.mark.parametrize(
    ("kind", "level", "paid"),
    [
        (_K.WEEKDAY, "C2", "6.54"),
        (_K.HOLIDAY, "C2", "13.08"),
        (_K.WEEKDAY, "C3", "0.00"),
    ],
    ids=["day", "holiday", "level-without-overtime"],
)
def test_banked_hours_take_half_of_the_premium(
    kind: OvertimeKind, level: str, paid: str
) -> None:
    """The hour becomes a rest; no premium, so nothing, at level C3."""
    event = OvertimeEvent(_THURSDAY, Decimal(4), kind=kind, banked=True)

    assert _paid(event, level=level) == [Decimal(paid)]


@pytest.mark.parametrize(
    ("kind", "level", "before", "paid"),
    [
        (_K.MULTIWEEK, "C2", 40, "0.00"),
        (_K.MULTIWEEK, "C2", 45, "7.13"),
        (_K.MULTIWEEK, "C2", 43, "3.57"),
        (_K.MULTIWEEK_SATURDAY, "C2", 45, "7.13"),
        (_K.MULTIWEEK, "C3", 45, "0.00"),
    ],
    ids=["up-to-45", "past-45", "across-45", "saturday-past-45", "level-c3"],
)
def test_multi_week_hours(
    kind: OvertimeKind, level: str, before: int, paid: str
) -> None:
    """The 15% alone, on the hours of the week past 45."""
    event = OvertimeEvent(
        _THURSDAY, Decimal(4), kind=kind, weekly_hours_before=Decimal(before)
    )

    assert _paid(event, level=level) == [Decimal(paid)]


def test_multi_week_hours_without_the_week_ask_for_it() -> None:
    """The run says that it left out the 15%."""
    result = _result(_hours(_K.MULTIWEEK))

    assert "overtime_tier_not_applied" in {i.code for i in result.issues}


@pytest.mark.parametrize(("shifts", "asked"), [(None, True), (False, False)])
def test_a_night_without_the_shifts_asks_for_them(
    *, shifts: bool | None, asked: bool
) -> None:
    """The column of the others is taken, and the run says so."""
    found = {i.code for i in _result(_hours(_K.NIGHT, shifts=shifts)).issues}

    assert ("overtime_shift_status_unknown" in found) is asked
