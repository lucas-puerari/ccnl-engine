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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.event.allocation.stretch.services import MEAN_PAY
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NightShiftEvent,
    NursingRestEvent,
    OvertimeEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    TravelAllowanceEvent,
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
    from collections.abc import Callable

    from italian_payroll_engine.event.facade import WorkEvent

_FULL = WeeklyHours(Decimal(40))
_HALF = WeeklyHours(Decimal(20))
_COMMERCIO = "commercio-confcommercio"
_LOGISTICA = "logistica-trasporto-confetra"
type _Terms = tuple[str, WeeklyHours]
_REDUCED = (("4", _FULL), ("4", _HALF))
_RAISED = (("4", _HALF), ("4", _FULL))
_PROMOTED = (("4", _FULL), ("3", _FULL))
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
        (23, 27, _PROMOTED, ("397.35", "238.41", "79.47", "31.15")),
        (2, 6, _TO_SALES, ("357.31", "214.39", "71.46", "28.00")),
        (2, 6, _FROM_SALES, ("342.51", "205.51", "68.50", "68.50")),
    ],
)
def test_a_sickness_on_one_side_of_the_change(
    first: int, last: int, terms: tuple[_Terms, ...], expected: tuple[str, ...]
) -> None:
    """Five days at the pay of their side: 5 x 71.461538 or 5 x 35.730769.

    Three days at 100%, the fourth and fifth at 50% by INPS and to 75% by the
    employer, on the net pay.  At level 3 the day is 79.470385.  A sales
    operator, 68.502308 a day, has the rules of the protocol: the employer
    adds the half INPS leaves of the fourth and fifth day.
    """
    result = _run(terms, SicknessEpisode("e", _day(first), _day(last)))

    assert _of(result, *_SICK) == _amounts(*expected)
    assert MEAN_PAY not in {i.code for i in result.issues}


def test_a_sickness_across_the_change() -> None:
    """9 to 20 November, from 40 to 20 hours: each side at its own pay.

    To the 14th six payable days at 71.461538, of which the three waiting
    days whole and three indemnified; from the 16th the units 7 to 11 of a
    month at 35.730769, 393.04 less 214.38 at a cent of rounding.
    """
    result = _run(_REDUCED, SicknessEpisode("e", _day(9), _day(20)))
    later = ("0_from_16_abs", "0_from_16_inps", "0_from_16_intg")

    assert _of(result, *_SICK) == _amounts("428.77", "214.39", "107.19", "42.01")
    assert _of(result, *later) == _amounts("178.65", "89.33", "35.00")
    assert "0_from_16_crnz" not in _items(result)
    assert MEAN_PAY not in {i.code for i in result.issues}


@pytest.mark.parametrize(("first", "last"), [(9, 20), (2, 6)])
def test_an_issue_of_the_days_is_said_once(first: int, last: int) -> None:
    """The INPS base of the month before, for two sides as for one."""
    result = _run(_REDUCED, SicknessEpisode("e", _day(first), _day(last)))
    asked = [i for i in result.issues if i.code == "sickness_inps_base_unknown"]

    assert len(asked) == 1


def test_a_month_without_a_day_worked() -> None:
    """Sick to the 15th, on maternity leave from the 16th: the mean pay.

    Each event is on one side, but only the mean leaves of the month what it
    left before, a 26th of 1,374.92 for the 25 payable days: 687.47 for the
    thirteen of the leave.
    """
    result = _run(
        _REDUCED,
        SicknessEpisode("e", _day(1), _day(15)),
        MaternityLeaveEvent(_day(16), _day(30)),
    )
    noted = [i for i in result.issues if i.code == MEAN_PAY]

    assert _of(result, "0_abs", "1_abs") == _amounts("634.57", "687.47")
    assert [i.capability for i in noted] == ["sickness", "maternity_leave"]
    assert noted[0].message == (
        "the pay changes inside the month: the days from 2026-11-01 to "
        "2026-11-15 are deducted and paid at the mean pay of the month, not each "
        "at its own, because no day is worked"
    )
    assert noted[0].status is CalculationStatus.PROVISIONAL
    assert noted[0].cause is IssueCause.CONDITION
    assert noted[0].blocks is False


def test_electoral_duty_on_a_sunday_of_a_month_of_sickness() -> None:
    """The day keeps its own pay, 35.73; only the sickness is at the mean."""
    result = _run(
        _REDUCED,
        SicknessEpisode("e", _day(1), _day(30)),
        PollingDutyEvent((_day(29),), compensatory_rest=False),
    )

    assert _of(result, "1_polling_duty") == _amounts("35.73")
    assert [i.capability for i in result.issues if i.code == MEAN_PAY] == ["sickness"]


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


@pytest.mark.parametrize(
    ("days", "expected"), [((8,), "71.46"), ((29,), "35.73"), ((15, 16), "107.19")]
)
def test_the_days_of_electoral_duty(days: tuple[int, ...], expected: str) -> None:
    """A 26th each: 71.461538 to the 15th and 35.730769 from the 16th."""
    duty = PollingDutyEvent(tuple(map(_day, days)), compensatory_rest=False)

    assert _of(_run(_REDUCED, duty), "0_polling_duty") == _amounts(expected)


@pytest.mark.parametrize(("day", "expected"), [(4, "142.92"), (24, "71.46")])
def test_a_trip_paid_on_a_share_of_the_pay(day: int, expected: str) -> None:
    """Commercio pays twice the daily pay of the date of the trip."""
    trip = TravelAllowanceEvent(
        _day(day),
        1,
        True,
        "none",
        overnight=True,
        mission_hours=Decimal(24),
        tfr_base="none",
    )

    assert _of(_run(_REDUCED, trip), "0") == _amounts(expected)


@pytest.mark.parametrize(("day", "expected"), [(4, "12.41"), (24, "13.47")])
def test_the_hours_of_travel_of_a_trip(day: int, expected: str) -> None:
    """Laterizi, three hours at 35% of the hour of the level then held.

    Minimo and contingenza over 174: 2,056.75 at level C, 2,231.55 at B.
    """
    trip = TravelAllowanceEvent(
        _day(day),
        1,
        True,
        "both",
        hours_away=Decimal(10),
        travel_hours=Decimal(3),
    )
    promoted = (("C", _FULL), ("B", _FULL))
    result = _run(promoted, trip, ccnl_id="laterizi-industria-f021")

    assert _of(result, "0") == _amounts(expected)


@pytest.mark.parametrize(
    ("first", "last", "terms", "expected"),
    [
        (2, 6, _REDUCED, ("357.31", "289.02", "356.33")),
        (23, 27, _REDUCED, ("178.66", "144.51", "178.16")),
        (23, 27, _RAISED, ("357.31", "289.02", "356.33")),
        (2, 14, _REDUCED, ("857.54", "751.46", "926.45")),
    ],
)
def test_a_leave_without_employer_pay(
    first: int, last: int, terms: tuple[_Terms, ...], expected: tuple[str, ...]
) -> None:
    """Parental at 80% and extraordinary leave, five days or thirteen, 71.461538 each.

    INPS pays a thirtieth of 1,858.00 x 14 / 12 a day, or a 365th of the pay
    of fourteen months.
    """
    parental = ParentalLeaveEvent(_day(first), _day(last), _BORN, _TAKEN)
    extraordinary = ExtraordinaryLeaveEvent(_day(first), _day(last))
    result, other = _run(terms, parental), _run(terms, extraordinary)

    assert _of(result, "0_abs", "0_inps") == _amounts(*expected[:2])
    assert _of(other, "0_abs", "0_inps") == _amounts(expected[0], expected[2])
    assert MEAN_PAY not in {i.code for i in (*result.issues, *other.issues)}


def test_a_leave_without_employer_pay_across_the_change() -> None:
    """9 to 20 November: six days at 71.461538 and five at 35.730769.

    INPS pays seven days of the calendar and five.
    """
    result = _run(_REDUCED, ParentalLeaveEvent(_day(9), _day(20), _BORN, _TAKEN))

    assert _items(result) == {
        "0_abs": Decimal("428.77"),
        "0_inps": Decimal("404.63"),
        "0_from_16_abs": Decimal("178.66"),
        "0_from_16_inps": Decimal("144.51"),
    }


@pytest.mark.parametrize(
    ("first", "last", "expected"), [(2, 14, "918.03"), (16, 27, "459.02")]
)
def test_a_long_leave_is_not_cut(first: int, last: int, expected: str) -> None:
    """Logistica, level 3 from 40 to 20 hours: ten working days, 91.802273 each.

    The eleven days left take 504.91, not eleven days at the mean of the month.
    """
    leave = ParentalLeaveEvent(_day(first), _day(last), _BORN, _TAKEN)
    result = _run((("3", _FULL), ("3", _HALF)), leave, ccnl_id=_LOGISTICA)

    assert _of(result, "0_abs") == _amounts(expected)


def test_a_month_of_leave_takes_off_all_its_pay() -> None:
    """The 1st to the 30th: the 1,374.92 of the month, at the mean, and a notice."""
    result = _run(_REDUCED, ParentalLeaveEvent(_day(1), _day(30), _BORN, _TAKEN))

    assert _of(result, "0_abs") == _amounts("1374.92")
    assert [i.capability for i in result.issues if i.code == MEAN_PAY] == [
        "parental_leave"
    ]


def test_a_month_of_one_pay() -> None:
    """Without a change nothing is priced apart and nothing is noted."""
    whole = (("4", _HALF), ("4", _HALF))
    result = _run(whole, SicknessEpisode("e", _day(9), _day(20)))

    assert _of(result, "0_abs") == _amounts("393.04")
    assert MEAN_PAY not in {i.code for i in result.issues}


def test_an_injury_of_one_day() -> None:
    """The day of the injury is paid by the employer: nothing is deducted."""
    result = _run(_REDUCED, WorkInjuryEvent(_day(10), _day(10)))

    assert not any(name.endswith("_abs") and v for name, v in _items(result).items())
    assert MEAN_PAY not in {i.code for i in result.issues}


def test_the_days_off_of_a_worker_who_rests_on_monday() -> None:
    """9 to 20 November: six days from Tuesday 10 and four from Tuesday 17.

    6 x 71.461538 = 428.77, and four at 35.730769, 142.92.
    """
    episode = SicknessEpisode("e", _day(9), _day(20))
    result = _run(_REDUCED, episode, rest_day=Weekday.MONDAY)

    assert _of(result, "0_abs", "0_from_16_abs") == _amounts("428.77", "142.92")


def test_the_third_sickness_of_the_month() -> None:
    """The first three days of the third illness of the year are paid 66%.

    From 20 to 40 hours: Monday 23 to Wednesday 25 at 71.461538, 214.38 whole.
    The two sides of the one before are one illness.
    """
    episodes = (
        SicknessEpisode(name, _day(first), _day(last), short_absence_exempt=False)
        for name, first, last in (("a", 3, 4), ("b", 13, 17), ("c", 23, 25))
    )
    result = _run(_RAISED, *episodes)

    assert _of(result, "2_crnz") == _amounts("141.49")


@pytest.mark.parametrize(("first", "expected"), [(2, "332.74"), (23, "357.17")])
def test_a_promotion_the_request_states_as_seniority(first: int, expected: str) -> None:
    """Five days of paternity at level 5 to the 15th, at level 4 from the 16th.

    1,730.23 and 1,857.28 a month; the seniority steps stay the 40.60 of level 5.
    """
    leave = PaternityLeaveEvent(_weekdays(first, first + 4))
    promoted = SeniorityPromotion(_day(16), "5")
    result = _run((("4", _FULL),) * 2, leave, promotion=promoted)

    assert _of(result, "0_abs") == _amounts(expected)


@pytest.mark.parametrize(
    ("ccnl_id", "levels", "event", "expected"),
    [
        ("anas", ("B1", "A"), _overtime, ("98.59", "0.00")),
        (
            "metalmeccanico-federmeccanica",
            ("C1", "B1"),
            _standby,
            ("5.87", "8.03"),
        ),
        (
            "studi-professionali-confprofessioni",
            ("3", "2"),
            _availability,
            ("306.31", "332.94"),
        ),
    ],
    ids=["overtime", "standby", "availability"],
)
def test_the_rules_of_the_level_of_the_day(
    ccnl_id: str,
    levels: tuple[str, str],
    event: Callable[[date], WorkEvent],
    expected: tuple[str, str],
) -> None:
    """What the clause gives the level held on the 4th, then on the 24th.

    ANAS: four hours at 130% of 2,730.06 x 13 / 12 over 156, none at level A.
    Federmeccanica: a day of standby of each band.  Studi professionali: half
    a month at 30% of 1,750.37 and of 1,902.50, with 14 months over 12.
    """
    terms = tuple((level, _FULL) for level in levels)
    found = [
        _of(_run(terms, event(_day(day)), ccnl_id=ccnl_id), "0")[0] for day in (4, 24)
    ]

    assert found == _amounts(*expected)


def test_a_marriage_leave_across_the_change() -> None:
    """INPS pays its seven days once, at the pay of the day the leave starts.

    2,097.27 x 7 / 26 = 564.65, and 623.85 with the 9.49% of the worker.
    """
    leave = DisabilityPermitEvent(
        tuple(map(_day, range(12, 27))), kind=InsuredPermitKind.MARRIAGE
    )
    result = _run(
        (("C1", _FULL), ("C1", _HALF)),
        leave,
        ccnl_id="metalmeccanico-federmeccanica",
        category=WorkerCategory.OPERAIO,
    )

    assert _items(result) == {"0_abs": Decimal("623.85"), "0_inps": Decimal("564.65")}


_LEVEL_2 = (("4", _FULL), ("2", _FULL))
_UP = (("3", _FULL), ("2", _FULL))
_DOWN = (("2", _FULL), ("3", _FULL))


def _off(first: int, last: int) -> AbsenceEvent:
    """Return an unpaid absence from ``first`` to ``last``.

    Returns:
        The absence, eight hours for each Monday to Friday.
    """
    days = len(_weekdays(first, last))
    return AbsenceEvent(
        _day(first),
        Decimal(8 * days),
        end_date=_day(last),
        working_days=days,
        no_pay_due=True,
    )


@pytest.mark.parametrize(
    ("ccnl_id", "terms", "expected", "kept"),
    [
        (_COMMERCIO, _LEVEL_2, "2101.66", "0"),
        (_LOGISTICA, _UP, "2165.88", "10.41"),
        (_LOGISTICA, _DOWN, "2152.57", "10.35"),
        (_COMMERCIO, _RAISED, "1412.08", "0"),
    ],
)
def test_a_month_without_work_takes_off_all_its_pay(
    ccnl_id: str, terms: tuple[_Terms, ...], expected: str, kept: str
) -> None:
    """Absent from the 1st to the 30th: only the holiday of Sunday the 1st is paid.

    The pay is the mean by payable day, 12 before the change and 13 after in
    Commercio, 10 and 11 in Logistica: 1,858.00 and 2,326.59; 2,019.65 and
    2,298.80; 929.00 and 1,858.00.  The cents are of the single elements.  The
    EDR of 2021 of Logistica, 9.70 and 11.06, stays: the month pays a holiday.
    """
    result = _run(terms, _off(1, 30), ccnl_id=ccnl_id)
    earned = sum(
        i.amount
        for i in result.pay_items
        if i.kind.endswith("_earning") and not i.item_id.startswith("sunday_holiday")
    )

    assert _of(result, "0") == _amounts(expected)
    assert earned == Decimal(expected) + Decimal(kept)


@pytest.mark.parametrize(
    ("ccnl_id", "terms", "expected"),
    [
        (_COMMERCIO, _LEVEL_2, ("970.00", "1131.66")),
        (_LOGISTICA, _UP, ("984.50", "1181.38")),
        (_LOGISTICA, _DOWN, ("978.45", "1174.12")),
        (_COMMERCIO, _RAISED, ("651.74", "760.34")),
    ],
)
def test_an_absence_takes_the_rest_beside_a_sickness(
    ccnl_id: str, terms: tuple[_Terms, ...], expected: tuple[str, str]
) -> None:
    """Sick to the 15th and absent from the 16th: together all the pay.

    2,101.66, 2,165.88, 2,152.57 and 1,412.08, less what the sickness takes.
    """
    sick = SicknessEpisode("s", _day(1), _day(15))
    result = _run(terms, sick, _off(16, 30), ccnl_id=ccnl_id)

    assert _of(result, "0_abs", "1") == _amounts(*expected)


def test_the_days_worked_beside_an_absence_keep_their_quota() -> None:
    """Calzaturiero, level 4 to 8: sick 2 to 12, absent 16 to 27, four days left.

    2,288.74 less two days at 77.150385 and two at 97.917308 is 1,938.60, less
    the 771.50 of ten sick days.  The 80 hours of the absence are worth more at
    level 8, 1,212.31, and less at the mean of the month.
    """
    result = _run(
        (("4", _FULL), ("8", _FULL)),
        SicknessEpisode("s", _day(2), _day(12)),
        _off(16, 27),
        ccnl_id="calzaturiero-assocalzaturifici",
    )

    assert _of(result, "0_abs", "1") == _amounts("771.50", "1167.10")


@pytest.mark.parametrize(
    ("levels", "last", "hours", "expected"),
    [
        (("4", "2"), 30, None, "977.09"),
        (("4", "2"), 31, 100, "1023.17"),
        (("2", "4"), 30, None, "818.68"),
        (("2", "4"), 31, 92, "764.64"),
        (("4", "4"), 30, None, "812.91"),
    ],
)
def test_the_hours_worked_beside_a_sickness_are_paid(
    levels: tuple[str, str], last: int, hours: int | None, expected: str
) -> None:
    """Terme art. 35, July 2026: sick 1 to 14, absent from the 15th, one day worked.

    8/173.33 is 76.212 at level 4 (1,651.24) and 92.146 at level 2 (1,996.46);
    the ten sick days take 762.12 or 921.46.  The month pays the mean:

    - 4 to 2, the 31st worked: 1,831.36 - 92.146 - 762.12 = 977.09;
    - 100 hours off in 13 days, half a day worked: 46.073 in place of 92.146;
    - 2 to 4, the 31st worked: 1,816.35 - 76.212 - 921.46 = 818.68;
    - 92 hours off, a day and a half: the 15th at 92.146 and half of 76.212;
    - level 4 all month: 1,651.24 - 76.212 - 762.12 = 812.91.
    """
    absence = AbsenceEvent(
        date(2026, 7, 15),
        Decimal(hours or 96),
        end_date=date(2026, 7, last),
        working_days=None if hours else 12,
        no_pay_due=hours is None,
    )
    result = _run(
        ((levels[0], _FULL), (levels[1], _FULL)),
        SicknessEpisode("s", date(2026, 7, 1), date(2026, 7, 14)),
        absence,
        ccnl_id="aziende-termali-federterme",
        month=7,
    )

    assert _of(result, "0_abs", "1") == _amounts(
        "762.12" if levels[0] == "4" else "921.46", expected
    )


@pytest.mark.parametrize(
    ("day", "expected"), [(11, "71.46"), (18, "35.73")], ids=["before", "after"]
)
def test_a_day_off_at_the_hours_of_its_day(day: int, expected: str) -> None:
    """From 40 to 20 hours on the 16th: a 26th of 1,858.00, then of 929.00."""
    event = AbsenceEvent(_day(day), Decimal(4), working_days=1)

    assert _of(_run(_REDUCED, event), "0") == _amounts(expected)
