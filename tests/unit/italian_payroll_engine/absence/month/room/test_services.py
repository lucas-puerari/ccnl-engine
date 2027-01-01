"""The absences of a month beside a sickness or a leave INPS pays.

Commercio 4th level, 2026: 1,843.66 a month, 1/26 is 70.91.  July has 27
Mondays to Saturdays, 13 of them from the 1st to the 15th and 14 from the
16th; February has 24, 12 in each half.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import InsuredTerms, insured_terms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.room.models import MonthRoom, StretchQuota
from italian_payroll_engine.absence.month.room.services import (
    insured_in_room,
    last_suspension,
    month_room,
    rest_deductions,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import event_hourly_terms
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRates

_D = Decimal


def _day(day: int, month: int) -> date:
    return date(2026, month, day)


def _parental(first: int, last: int, month: int = 7) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        _day(first, month),
        _day(last, month),
        date(2020, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
    )


def _sick(first: int, last: int, month: int = 7) -> SicknessEpisode:
    return SicknessEpisode("s", _day(first, month), _day(last, month))


def test_a_single_sickness_can_close_the_month() -> None:
    """The last suspension can take all the pay, not just 24/26 in February."""
    sickness = _sick(1, 28, month=2)
    day = frozenset({_day(1, 2)})
    assert last_suspension((), (), ()) is None
    assert last_suspension((sickness,), (day,), ()) == 0
    assert last_suspension((_parental(1, 28, month=2),), (day,), ()) == 0
    injury = WorkInjuryEvent(_day(1, 2), _day(28, 2))
    assert last_suspension((injury,), (day,), ()) is None


def _insured(pay: MonthPay | None) -> InsuredTerms:
    return InsuredTerms(
        employed=None,
        pay=pay,
        rates=cast("InsuredAbsenceRates", None),
        rules=None,
        hourly_divisor=_D(168),
        weekly_hours=_D(40),
        permanent=True,
        rule="",
        rule_version="",
    )


def test_no_room_without_a_monthly_pay_and_a_quota() -> None:
    """No insured terms, no quota, hours paid, no month or no pay."""
    chain = MonthlyPayChain(_D(2600), _D(0), ())
    quota = DailyQuota(DailyDivisorMethod.BY_26, _D(26))
    insured = _insured(MonthPay(chain, quota, 0, _D(0)))
    terms = HourlyTerms(pay_chain=chain, employed=(_day(1, 7), _day(31, 7)))
    leave = (_parental(1, 15),)
    room = month_room(leave, terms, insured)
    assert room is not None
    assert (room.limit, room.days_left, room.covered) == (_D(1300), 14, False)
    assert month_room(leave, terms, None) is None
    assert insured_in_room(insured, None, 0) is insured
    assert insured_in_room(None, room, 0) is None
    without = _insured(None)
    assert insured_in_room(without, room, 0) is without
    assert month_room(leave, terms, _insured(None)) is None
    hourly = replace(insured, paid_by_the_hour=True)
    assert month_room(leave, terms, hourly) is None
    assert month_room(leave, replace(terms, employed=None), insured) is None
    assert month_room(leave, replace(terms, pay_chain=None), insured) is None


@pytest.mark.parametrize(
    ("hours", "off", "limit"),
    [
        (None, None, "2479.77"),
        (None, "4", "2539.88"),
        ((), None, "2479.77"),
        ((), "2", "2539.88"),
        ((), "4", "2600.00"),
        ((3, 3, 3, 3, 8, 0, 0), None, "2359.54"),
        ((3, 3, 3, 3, 8, 0, 0), "6", "2539.88"),
        ((5, 5, 5, 5, 0, 0, 0), None, "2600.00"),
    ],
)
def test_a_month_by_the_hour_pays_the_hours_worked(
    hours: tuple[int, ...] | None, off: str | None, limit: str
) -> None:
    """2,600 / 173 x 8 = 120.23 for the one weekday left, half with 4 hours off.

    The same for the four hours of a part-timer paid 2,600 for half of them,
    30.06 each: 2,359.54 with eight on Friday the 31st, 2,600 with none.
    """
    chain = MonthlyPayChain(_D(2600), _D(0), ())
    quota = DailyQuota(DailyDivisorMethod.BY_HOURLY, _D(173), _D(8))
    insured = _insured(MonthPay(chain, quota, 0, _D(0)))
    span = (_day(1, 7), _day(31, 7))
    week = tuple(_D(h) for h in hours or ())
    terms = HourlyTerms(
        pay_chain=chain,
        employed=span,
        part_time=hours is not None,
        day_share=_D(1) if hours is None else _D("0.5"),
        pattern=WorkPattern(weekday_hours=week) if week else None,
    )
    late = () if off is None else (AbsenceEvent(_day(31, 7), _D(off)),)
    room = month_room((_parental(1, 30), *late), terms, insured)
    assert room is not None
    assert room.limit == _D(limit)
    assert not room.covered


def test_a_leave_deducts_its_quota_within_the_room_of_the_month() -> None:
    """2,600 by 26: 1-15 July is 13 days, 1,300; less room leaves less.

    Without a room the leave deducts its quota; the one that takes the rest
    of the month deducts all of the room.
    """
    chain = MonthlyPayChain(_D(2600), _D(0), ())
    pay = MonthPay(chain, DailyQuota(DailyDivisorMethod.BY_26, _D(26)), 0, _D(0))
    span = (_day(1, 7), _day(15, 7))
    assert pay.taken(*span) == (_D(13), _D(1300))
    assert replace(pay, room=_D(1400)).taken(*span) == (_D(13), _D(1300))
    assert replace(pay, room=_D(900)).taken(*span) == (_D(13), _D(900))
    rest = replace(pay, room=_D(1400), takes_rest=True)
    assert rest.taken(*span) == (_D(13), _D(1400))
    assert pay.bounded(_D(1300)) == _D(1300)
    assert replace(pay, room=_D(900)).bounded(_D(1300)) == _D(900)
    assert rest.bounded(_D(1300)) == _D(1400)


def test_without_derived_absences_the_room_sets_no_event_deductions() -> None:
    """A caller-priced absence keeps its own rate even when a room exists."""
    terms = HourlyTerms()
    event = AbsenceEvent(_day(1, 7), _D(8), hourly_rate=_D(10))
    room = MonthRoom(pay=_D(2600), limit=_D(1300), days_left=13, covered=False)
    assert rest_deductions((event,), terms, room, lambda _: terms) == {}


@pytest.mark.parametrize("last", [28, 29, 30])
def test_equivalent_full_month_of_vertical_leave_deducts_all_ordinary_pay(
    last: int,
) -> None:
    """With no remaining roster days, all 26 equivalent quotas belong to leave."""
    leave = _parental(1, last)
    req = replace(
        _req(7, leave, slug="commercio-confcommercio", level="4"),
        weekly_hours=WeeklyHours(_D(24)),
        full_time_weekly_hours=WeeklyHours(_D(40)),
        work_pattern=WorkPattern(
            weekday_hours=(_D(8), _D(8), _D(8), _D(0), _D(0), _D(0), _D(0))
        ),
    )
    run = build_context(req, bundled_repository(), bundled_policies())
    insured = insured_terms(run)
    room = month_room((leave,), event_hourly_terms(run), insured)
    assert room is not None
    # July 29 is the final rostered Wednesday. Ordinary cash is 60% of 1781.68.
    salary = _D("1069.01")
    assert room.pay == salary
    # Commercio art. 214 keeps one quota when at least one payable day is left.
    assert room.limit == (
        salary if last >= 29 else salary - (salary / 26).quantize(_D(".01"))
    )


def test_a_leave_of_half_a_changed_month_keeps_its_quotas() -> None:
    """A day is worth 50 to 15 July and 100 from the 16th, in a pay of 1,950.

    The leave holds 13 of the 27 days, all at 100: 1,300, though the days left
    (13 at 50 and one at 100) would allow 1,200.
    """
    chain = MonthlyPayChain(_D(1950), _D(0), ())
    quota = DailyQuota(DailyDivisorMethod.BY_26, _D(26))
    room = month_room(
        (_parental(17, 31),),
        HourlyTerms(pay_chain=chain, employed=(_day(1, 7), _day(31, 7))),
        _insured(MonthPay(chain, quota, 0, _D(0))),
        (StretchQuota(_day(1, 7), _D(50)), StretchQuota(_day(16, 7), _D(100))),
    )
    assert room is not None
    assert (room.limit, room.days_left) == (_D(1300), 14)
