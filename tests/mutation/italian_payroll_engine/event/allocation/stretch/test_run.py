"""The events of a month whose terms change, each at the pay of its days.

November 2026, Commercio, the change on Monday 16.  Level 4, hired in 2020:
1,858.00 a month at 40 hours and 929.00 at 20, a day a 26th of it, 71.461538
or 35.730769; an hour is a 168th of the full-time pay.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.absence.insured.permit.inputs import InsuredPermitKind
from italian_payroll_engine.absence.month.room.models import MonthRoom
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.event.allocation.stretch.services import MEAN_PAY, _at_mean
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NightShiftEvent,
    NursingRestEvent,
    OvertimeEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.availability.inputs import (
    IntermittentAvailabilityEvent,
)
from italian_payroll_engine.working_time.standby.inputs import StandbyEvent, StandbyKind

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent

_FULL = WeeklyHours(Decimal(40))
_HALF = WeeklyHours(Decimal(20))
_COMMERCIO = "commercio-confcommercio"
_LOGISTICA = "logistica-trasporto-confetra"
type _Terms = tuple[str, WeeklyHours]
_REDUCED = (("4", _FULL), ("4", _HALF))
_RAISED = (("4", _HALF), ("4", _FULL))
_PROMOTED = (("4", _FULL), ("3", _FULL))
_PROMOTED_AND_REDUCED = (("4", _FULL), ("3", _HALF))
_TO_SALES = (("4", _FULL), ("OV1", _FULL))
_FROM_SALES = (("OV1", _FULL), ("4", _FULL))


def _day(day: int) -> date:
    return date(2026, 11, day)


def _run(
    terms: tuple[_Terms, ...],
    *events: WorkEvent,
    rest_day: Weekday = Weekday.SUNDAY,
    ccnl_id: str = "commercio-confcommercio",
    promotion: SeniorityPromotion | None = None,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    month: int = 11,
) -> PeriodResult:
    """Return the result of a month whose terms change on the 16th.

    Returns:
        The run at the last of ``terms``; one of them holds the whole month.
    """
    segments = tuple(
        MonthSegment(date(2026, month, first), *of)
        for first, of in zip((1, 16, 21), terms, strict=False)
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 30),
            run=PayrollRun(RunKind.REGULAR, month, 2026),
            ccnl_id=ccnl_id,
            level_code=terms[-1][0],
            opening_state=PeriodState.zero(),
            events=events,
            roles=frozenset(),
            category=category,
            seniority=replace(
                SeniorityFact.since(date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS),
                promotion=promotion,
            ),
            weekly_hours=terms[-1][1],
            weekly_rest_day=rest_day,
            full_time_weekly_hours=_FULL,
            month_segments=segments if terms[0] != terms[1] else (),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _items(result: PeriodResult) -> dict[str, Decimal]:
    """Return the items of the events of a run.

    Returns:
        The amount of each, its id without the run.
    """
    return {
        i.item_id.partition("_evt")[2]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }


def _amounts(*values: str) -> list[Decimal]:
    return [Decimal(v) for v in values]


def _of(result: PeriodResult, *names: str) -> list[Decimal]:
    items = _items(result)
    return [items[name] for name in names]


_SICK = ("0_abs", "0_crnz", "0_inps", "0_intg")


def _overtime(day: date) -> WorkEvent:
    return OvertimeEvent(day, Decimal(4))


def _standby(day: date) -> WorkEvent:
    return StandbyEvent(day, StandbyKind.WORKED_DAY, Decimal(1))


def _availability(day: date) -> WorkEvent:
    return IntermittentAvailabilityEvent(day, Decimal("0.5"))


@pytest.mark.parametrize(
    ("first", "last", "terms", "expected"),
    [
        (2, 6, _REDUCED, ("357.31", "214.39", "71.46", "28.00")),
        (23, 27, _REDUCED, ("178.66", "107.19", "35.74", "14.00")),
        (2, 6, _RAISED, ("178.66", "107.19", "35.74", "14.00")),
        (23, 27, _RAISED, ("357.31", "214.39", "71.46", "28.00")),
        (2, 6, _PROMOTED, ("357.31", "214.39", "71.46", "28.00")),
        (23, 27, _PROMOTED, ("397.35", "238.41", "79.47", "31.15")),
        (2, 6, _PROMOTED_AND_REDUCED, ("357.31", "214.39", "71.46", "28.00")),
        (23, 27, _PROMOTED_AND_REDUCED, ("198.67", "119.21", "39.73", "15.57")),
        (2, 6, _TO_SALES, ("357.31", "214.39", "71.46", "28.00")),
        (2, 6, _FROM_SALES, ("342.51", "205.51", "68.50", "68.50")),
    ],
)
def test_a_sickness_on_one_side_of_the_change(
    first: int, last: int, terms: tuple[_Terms, ...], expected: tuple[str, ...]
) -> None:
    """Five days at the pay of their side: 5 x 71.461538 or 5 x 35.730769.

    Three days at 100%, the fourth and fifth at 50% by INPS and to 75% by the
    employer, on the net pay. At level 3 the day is 79.470385 or 39.735192
    at half time. A sales
    operator, 68.502308 a day, has the rules of the protocol: the employer
    adds the half INPS leaves of the fourth and fifth day.
    """
    result = _run(terms, SicknessEpisode("e", _day(first), _day(last)))

    assert _of(result, *_SICK) == _amounts(*expected)
    assert MEAN_PAY not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("terms", "expected"),
    [
        (_REDUCED, ("178.65", "89.33", "35.00")),
        (_PROMOTED, ("397.35", "198.68", "77.85")),
        (_PROMOTED_AND_REDUCED, ("198.68", "99.34", "38.93")),
    ],
)
def test_a_sickness_across_the_change(
    terms: tuple[_Terms, ...], expected: tuple[str, ...]
) -> None:
    """9 to 20 November: six level-4 days at 71.461538, then five dated days.

    Before the change the three waiting days are whole and three days are
    indemnified. After the change the rates are 35.730769, 79.470385 and
    39.735192 respectively; the deduction uses cumulative component rounding.
    """
    result = _run(terms, SicknessEpisode("e", _day(9), _day(20)))
    later = ("0_from_16_abs", "0_from_16_inps", "0_from_16_intg")

    assert _of(result, *_SICK) == _amounts("428.77", "214.39", "107.19", "42.01")
    assert _of(result, *later) == _amounts(*expected)
    assert "0_from_16_crnz" not in _items(result)
    assert MEAN_PAY not in {i.code for i in result.issues}


@pytest.mark.parametrize(("first", "last"), [(9, 20), (2, 6)])
def test_an_issue_of_the_days_is_said_once(first: int, last: int) -> None:
    """The INPS base of the month before, for two sides as for one."""
    result = _run(_REDUCED, SicknessEpisode("e", _day(first), _day(last)))
    asked = [i for i in result.issues if i.code == "sickness_inps_base_unknown"]

    assert len(asked) == 1


def test_a_month_without_a_day_worked() -> None:
    """Sick to the 15th, maternity from the 16th: 12/26 of 1,858, then 13/26 of 929."""
    result = _run(
        _REDUCED,
        SicknessEpisode("e", _day(1), _day(15)),
        MaternityLeaveEvent(_day(16), _day(30)),
    )
    assert _of(result, "0_abs", "1_abs") == _amounts("857.54", "464.51")
    assert MEAN_PAY not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("event", "covered", "expected"),
    [
        (MaternityLeaveEvent(_day(1), _day(30)), True, True),
        (MaternityLeaveEvent(_day(1), _day(30)), None, False),
        (MaternityLeaveEvent(_day(1), _day(30)), False, False),
        (MaternityLeaveEvent(_day(1), _day(15)), True, False),
        (MaternityLeaveEvent(_day(16), _day(30)), True, False),
        (SicknessEpisode("s", _day(1), _day(30)), True, False),
        (DisabilityPermitEvent((_day(1), _day(30))), True, False),
    ],
)
def test_only_a_whole_calendar_suspension_keeps_the_mean(
    event: MaternityLeaveEvent | DisabilityPermitEvent | SicknessEpisode,
    covered: bool | None,
    expected: bool,
) -> None:
    """The exception is for one continuous non-sickness suspension only."""
    room = (
        None if covered is None else MonthRoom(Decimal(100), Decimal(100), 0, covered)
    )
    span = event.within(_day(1), _day(30))
    assert span is not None
    assert _at_mean(event, span, room) is expected


def test_electoral_duty_on_a_sunday_of_a_month_of_sickness() -> None:
    """Both events keep dated pay, including the sickness across the change."""
    result = _run(
        _REDUCED,
        SicknessEpisode("e", _day(1), _day(30)),
        PollingDutyEvent((_day(29),), compensatory_rest=False),
    )

    assert _of(result, "1_polling_duty", "0_abs", "0_from_16_abs") == _amounts(
        "35.73", "857.54", "464.51"
    )
    assert "0_from_16_crnz" not in _items(result)
    assert MEAN_PAY not in {i.code for i in result.issues}


def test_two_sicknesses_share_the_units_of_the_month() -> None:
    """One on each side, from 20 to 40 hours: each at its pay.

    2 to 6 and 23 to 27 November: five days at 35.730769, then the units 6 to
    10 of a month at 71.461538, 714.62 less 357.31, a cent of rounding apart.
    """
    result = _run(
        _RAISED,
        SicknessEpisode("a", _day(2), _day(6)),
        SicknessEpisode("b", _day(23), _day(27)),
    )

    deducted = _of(result, "0_abs", "1_abs")
    assert deducted == _amounts("178.66", "357.30")


@pytest.mark.parametrize(
    ("first", "last", "expected"),
    [(2, 10, ("571.69", "520.24")), (20, 30, ("321.58", "317.92"))],
)
def test_a_maternity_leave(first: int, last: int, expected: tuple[str, ...]) -> None:
    """From 40 to 20 hours, the deduction and the INPS indemnity.

    Eight payable days at 71.461538; nine at 35.730769.  INPS pays 80% of a
    30th with the two ratei, 57.804 a day for nine days, 28.902 for eleven.
    """
    result = _run(_REDUCED, MaternityLeaveEvent(_day(first), _day(last)))

    assert _of(result, "0_abs", "0_inps") == _amounts(*expected)


@pytest.mark.parametrize(
    ("first", "last", "expected"),
    [(2, 10, "500.23"), (15, 27, "393.04"), (20, 27, "214.39")],
)
def test_a_work_injury(first: int, last: int, expected: str) -> None:
    """From 40 to 20 hours: the day of the injury is paid by the employer.

    3 to 10 November: seven payable days at 71.461538.  Hurt on Sunday 15,
    away from the 16th: eleven at 35.730769, all after the change.  21 to 27:
    six at 35.730769.
    """
    result = _run(_REDUCED, WorkInjuryEvent(_day(first), _day(last)))

    assert _of(result, "0_abs") == _amounts(expected)
    assert MEAN_PAY not in {i.code for i in result.issues}


def test_an_injury_across_the_change() -> None:
    """Hurt on 10 November, to the 20th, from 40 to 20 hours.

    11 to 14: four payable days at 71.461538; 16 to 20: five at 35.730769.
    The three waiting days are all before the change.
    """
    result = _run(_REDUCED, WorkInjuryEvent(_day(10), _day(20)))

    assert _of(result, "0_abs", "0_from_16_abs") == _amounts("285.85", "178.66")
    assert "0_from_16_crnz" not in _items(result)


def test_a_maternity_leave_across_the_change() -> None:
    """9 to 20 November: the days of each side, as a leave across two months.

    Seven days of INPS at 57.804 and five at 28.902.
    """
    result = _run(_REDUCED, MaternityLeaveEvent(_day(9), _day(20)))

    assert _of(result, "0_inps", "0_from_16_inps") == _amounts("404.63", "144.51")


@pytest.mark.parametrize(
    ("day", "expected"),
    [(10, ("50.87", "13.27", "71.46")), (20, ("56.57", "14.76", "79.47"))],
)
def test_the_hours_of_a_day_at_its_level(day: int, expected: tuple[str, ...]) -> None:
    """Level 4 to the 15th and level 3 from the 16th.

    Four hours of overtime at 115%, the 15% of eight night hours and eight
    hours of absence, at 11.059524 or 12.298988 an hour: the eight stop at the
    day, 168 of them / 26 = 71.46 or 79.47.
    """
    found = [
        _of(_run(_PROMOTED, event), "0")[0]
        for event in (
            OvertimeEvent(_day(day), Decimal(4)),
            NightShiftEvent(_day(day), hours=Decimal(8)),
            AbsenceEvent(_day(day), Decimal(8), no_pay_due=True),
        )
    ]

    assert found == _amounts(*expected)


def test_an_absence_across_a_change_of_level() -> None:
    """Friday 13 to Monday 16, 16 hours, four calendar days.

    Three at level 4 and one at level 3: 16 hours at 11.369405, 181.91.
    """
    event = AbsenceEvent(_day(13), Decimal(16), end_date=_day(16), no_pay_due=True)

    assert _of(_run(_PROMOTED, event), "0") == _amounts("181.91")


def _weekdays(first: int, last: int) -> tuple[date, ...]:
    """Return the Mondays to Fridays of a span.

    Returns:
        The days, in order.
    """
    return tuple(d for d in map(_day, range(first, last + 1)) if d.weekday() < 5)


_TAKEN = ParentalLeaveTaken(own_days=0, enhanced_days=0, shared_days=0)
_BORN = date(2026, 2, 1)


@pytest.mark.parametrize(
    ("first", "expected"),
    [(2, ("357.31", "361.28")), (23, ("178.66", "180.64"))],
    ids=["before", "after"],
)
def test_the_days_an_insurer_pays_whole(first: int, expected: tuple[str, str]) -> None:
    """Paternity and gender violence, five days, from 40 to 20 hours.

    INPS pays a 30th with the two ratei, 72.255556 or 36.127778 a day.
    """
    days = _weekdays(first, first + 4)

    for leave in (PaternityLeaveEvent(days), GenderViolenceLeaveEvent(days)):
        found = _of(_run(_REDUCED, leave), "0_abs", "0_inps")
        assert found == _amounts(*expected)


def test_a_recall_across_the_change() -> None:
    """12 to 18 November: three payable days before the change, three after."""
    result = _run(_REDUCED, MilitaryRecallEvent(_day(12), _day(18)))

    assert _of(result, "0_abs", "0_from_16_abs") == _amounts("214.39", "107.19")


def test_days_that_skip_a_stretch() -> None:
    """Permits on 9, 10 and 23 November; the hours are 30 from 16 to 20.

    Two days at 71.461538 and one at 35.730769, nothing for the stretch
    between them.
    """
    terms = (("4", _FULL), ("4", WeeklyHours(Decimal(30))), ("4", _HALF))
    result = _run(terms, DisabilityPermitEvent((_day(9), _day(10), _day(23))))
    items = _items(result)

    assert _of(result, "0_abs", "0_from_21_abs") == _amounts("142.92", "35.73")
    assert not any("from_16" in name for name in items)


@pytest.mark.parametrize(("day", "expected"), [(10, "22.12"), (20, "24.60")])
def test_the_hours_of_a_rest_at_their_level(day: int, expected: str) -> None:
    """Two hours of nursing rest at 11.059524 and at 12.298988."""
    rest = NursingRestEvent((LeaveHours(_day(day), Decimal(2)),), _BORN)

    assert _of(_run(_PROMOTED, rest), "0_abs", "0_inps") == _amounts(expected, expected)


@pytest.mark.parametrize("day", [10, 20])
def test_the_hours_of_a_medical_permit_at_the_week_of_the_day(day: int) -> None:
    """INPS divides by the hours of a day of the week then in force.

    Two thirds of 72.255556 over 8 hours, or of 36.127778 over 4, for two
    hours: 12.04 on both sides.
    """
    permit = DisabilityPermitEvent(
        (), (LeaveHours(_day(day), Decimal(2)),), InsuredPermitKind.MEDICAL
    )

    assert _of(_run(_REDUCED, permit), "0_inpshours") == _amounts("12.04")
