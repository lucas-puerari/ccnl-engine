"""Telecomunicazioni art. 30 c. 11: the overtime table.

Coordinated text of the CCNL of 11 November 2025, PDF p. 82, on the hourly
quota of minimo, superminimi, seniority and contingenza.  Workers on "turni
avvicendati" and "restante personale": "diurno prime due ore" 25% and 25%, "ore
successive nella stessa giornata" 30% and 30%, "festivo" 55% and 55%, "festivo
con riposo compensativo" 35% and 35%, "notturno prime due ore" 40% and 50%,
"notturno ore successive" 45% and 50%, "notturno festivo" 65% and 75%,
"notturno festivo con riposo compensativo" 50% and 55%.

Level C2, March 2026 (p. 154): TEM 2,014.74 and ERS 41.86, 2,056.60 a month.
The hour is the whole pay over 173 (art. 40 c. 2), 11.8879, 47.5514 for four.
The premium leaves out the ERS, "Elemento Retributivo di Settore", which p. 153
keeps apart from minimi, ex contingenza and EDR: 2,014.74 over 173, 11.6459.
By day 25% of two hours and 30% of two are 12.8105 on it: 60.36.  At night on
shifts 40% and 45%, 19.7980: 67.35.

Time bank (p. 83): "la maggiorazione onnicomprensiva pari al 50% di quella
prevista per il lavoro straordinario": by day half of 12.8105 (two hours at 25%
and two at 30%), 6.41, on a holiday half of 25.6210, 12.81.

Multi-week schedule (art. 26 c. 3, p. 73): "Per le prestazioni eventualmente
eccedenti le 45 ore settimanali [...] del 15%": two hours are 3.49, four 6.99.

Moved hours (art. 26 c. 2, p. 73): "Per le ore di lavoro non coincidenti con la
collocazione ordinaria, verrà corrisposta una maggiorazione del 15%", on the same
elements: four hours are 6.99, at C3 (2,268.50 over 173, 13.1127) 7.87.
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
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    events_pay,
    run_tlc,
)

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
        ((_hours(_K.WEEKDAY, hours=2),), ["29.60"]),
        ((_hours(_K.WEEKDAY),), ["60.36"]),
        (
            (_hours(_K.WEEKDAY, hours=2), _hours(_K.WEEKDAY, hours=2)),
            ["29.60", "30.76"],
        ),
        ((_hours(_K.HOLIDAY),), ["73.17"]),
        ((_hours(_K.REST_DAY),), ["73.17"]),
        ((_hours(_K.SUNDAY, shifts=True),), ["60.36"]),
        ((_hours(_K.HOLIDAY_COMPENSATORY_REST),), ["63.86"]),
        ((_hours(_K.NIGHT),), ["70.84"]),
        ((_hours(_K.NIGHT, shifts=True),), ["67.35"]),
        ((_hours(_K.NIGHT_HOLIDAY),), ["82.49"]),
        ((_hours(_K.NIGHT_HOLIDAY, shifts=True),), ["77.83"]),
        ((_hours(_K.NIGHT_SUNDAY),), ["70.84"]),
        ((_hours(_K.NIGHT_SUNDAY, shifts=True),), ["67.35"]),
        ((_hours(_K.NIGHT_HOLIDAY_COMPENSATORY_REST),), ["73.17"]),
        ((_hours(_K.NIGHT_HOLIDAY_COMPENSATORY_REST, shifts=True),), ["70.84"]),
    ],
    ids=[
        "day-first-two",
        "day",
        "day-after-two-earlier",
        "holiday",
        "rest-day",
        "sunday-with-rest",
        "holiday-with-rest",
        "night",
        "night-shifts",
        "night-holiday",
        "night-holiday-shifts",
        "night-sunday-with-rest",
        "night-sunday-with-rest-shifts",
        "night-holiday-with-rest",
        "night-holiday-with-rest-shifts",
    ],
)
def test_four_overtime_hours(
    events: tuple[OvertimeEvent, ...], paid: list[str]
) -> None:
    """Art. 30 c. 11 p. 82, by the kind of the hours and the shifts.

    Art. 29 c. 2 p. 80: 'questa ultima è considerata giorno lavorativo';
    Sunday with weekly rest elsewhere uses the ordinary overtime column.
    """
    assert _paid(*events) == [Decimal(p) for p in paid]


@pytest.mark.parametrize(
    ("kind", "paid"), [(_K.SUNDAY, "56.90"), (_K.NIGHT_SUNDAY, "63.48")]
)
def test_crm_ordinary_sunday_overtime(kind: OvertimeKind, paid: str) -> None:
    """Art. 29 c. 2 p. 80 declares Sunday a workday; art. 30 c. 11 p. 82.

    Four April CRM C1 hours: 4 x 1938.73 / 173 plus 1898.73 / 173 times
    (2 x 0.25 + 2 x 0.30) for day, (2 x 0.40 + 2 x 0.45) for night.
    """
    event = OvertimeEvent(
        date(2026, 4, 12), Decimal(4), kind=kind, in_periodic_shift=True
    )
    result = run_tlc(
        4, level="CRM-C1", employer={"subsector": "crm_bpo"}, events=(event,)
    )
    assert events_pay(result) == [paid]


def test_supplementary_hours_take_the_same_table() -> None:
    """C. 2: past a company week of 38 hours, two up to 40 and two beyond."""
    event = OvertimeEvent(_THURSDAY, Decimal(4), weekly_hours_before=Decimal(38))

    assert _paid(event) == [Decimal("60.36")]


@pytest.mark.parametrize(
    ("kind", "level", "paid"),
    [
        (_K.WEEKDAY, "C2", "6.41"),
        (_K.HOLIDAY, "C2", "12.81"),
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
        (_K.MULTIWEEK, "C2", 45, "6.99"),
        (_K.MULTIWEEK, "C2", 43, "3.49"),
        (_K.MULTIWEEK_SATURDAY, "C2", 45, "6.99"),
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


@pytest.mark.parametrize(("level", "paid"), [("C2", "6.99"), ("C3", "7.87")])
def test_hours_moved_out_of_the_timetable(level: str, paid: str) -> None:
    """The 15% alone, at C3 too: the hours are not past the normal ones."""
    assert _paid(_hours(_K.MOVED_HOURS), level=level) == [Decimal(paid)]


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
