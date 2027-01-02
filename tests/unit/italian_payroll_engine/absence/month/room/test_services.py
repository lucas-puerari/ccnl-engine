"""The absences of a month beside a sickness or a leave INPS pays.

Commercio 4th level, 2026: 1,843.66 a month, 1/26 is 70.91.  July has 27
Mondays to Saturdays, 13 of them from the 1st to the 15th and 14 from the
16th; February has 24, 12 in each half.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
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
from tests.unit.italian_payroll_engine.absence.month.quota_builders import (
    CHAIN,
    days_off,
    month_terms,
)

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


@pytest.mark.parametrize("extra_event", [True, False])
def test_last_suspension_rejects_misaligned_dates(*, extra_event: bool) -> None:
    """The dates must correspond to the events before a closing index is selected."""
    events = (_sick(1, 1),) if extra_event else ()
    dates = () if extra_event else (frozenset({_day(1, 7)}),)
    with pytest.raises(ValueError, match=r"zip\(\).*argument 2 is (shorter|longer)"):
        last_suspension(events, dates, ())


def _insured(pay: MonthPay | None) -> InsuredTerms:
    return InsuredTerms(
        employed=None,
        pay=pay,
        rates=load_insured_absence_rates(),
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
    ("hours", "off", "limit", "leave_end"),
    [
        (None, None, "2479.77", 30),
        (None, "4", "2539.88", 30),
        ((), None, "2479.77", 30),
        ((), "2", "2539.88", 30),
        ((), "4", "2600.00", 30),
        ((3, 3, 3, 3, 8, 0, 0), None, "2359.54", 30),
        ((3, 3, 3, 3, 8, 0, 0), "6", "2539.88", 30),
        ((5, 5, 5, 5, 0, 0, 0), None, "2600.00", 30),
        ((10, 10, 0, 0, 0, 0, 0), None, "1202.31", 8),
    ],
)
def test_a_month_by_the_hour_pays_the_hours_worked(
    hours: tuple[int, ...] | None, off: str | None, limit: str, leave_end: int
) -> None:
    """2,600 / 173 x 8 = 120.23 for the one weekday left, half with 4 hours off.

    The same for the four hours of a part-timer paid 2,600 for half of them,
    30.06 each: 2,359.54 with eight on Friday the 31st, 2,600 with none.
    On Mondays and Tuesdays alone July has 80 hours. The half-month floor
    is 40 hours at 2,600 / (173 / 2), or 1,202.31; 60 hours remain worked.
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
    room = month_room((_parental(1, leave_end), *late), terms, insured)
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


@pytest.mark.parametrize(
    ("covered", "index", "options", "expected"),
    [
        (True, 1, {}, 2400),
        (True, 1, {"final": False}, 600),
        (True, 0, {}, 600),
        (False, 1, {}, 500),
        (False, 1, {"cash_only": True}, 600),
    ],
)
def test_insured_leave_reserves_paid_quotas_unless_using_cash_only(
    *, covered: bool, index: int, options: dict[str, bool], expected: int
) -> None:
    """200 already posted leaves 500 of the cap and 2,400 of cash.

    A six-day leave at 100 per day can take all the cash only when it closes
    a covered month; otherwise it takes its own quota or the lower cap.
    """
    quota = DailyQuota(DailyDivisorMethod.BY_26, _D(26))
    insured = _insured(MonthPay(CHAIN, quota, 0, _D(0)))
    room = MonthRoom(_D(2600), _D(700), 0 if covered else 20, covered, 1, _D(200))

    found = insured_in_room(insured, room, index, **options)

    assert found is not None
    assert found.pay is not None
    assert found.pay.taken(_day(6, 7), _day(11, 7)) == (_D(6), _D(expected))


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
    # Full-roster leave fills the first 26 dates through Thursday the 30th.
    assert room.days_left == (1 if last >= 29 else 3)


@pytest.mark.parametrize(
    ("method", "divisor", "week", "pay"),
    [
        (DailyDivisorMethod.BY_26, 26, None, 1950),
        (DailyDivisorMethod.BY_22, 22, 6, 1900),
    ],
)
def test_a_leave_of_half_a_changed_month_keeps_its_quotas(
    method: DailyDivisorMethod, divisor: int, week: int | None, pay: int
) -> None:
    """A day is worth 50 to 15 July and 100 from the 16th, in a pay of 1,950.

    The leave holds 13 of the 27 days, all at 100: 1,300, though the days left
    (13 at 50 and one at 100) would allow 1,200.
    The six-day week still counts Saturdays under a divisor of 22, so the
    same half-month floor applies to the second pay of 1,900.
    """
    chain = MonthlyPayChain(_D(pay), _D(0), ())
    quota = DailyQuota(method, _D(divisor))
    room = month_room(
        (_parental(17, 31),),
        HourlyTerms(
            pay_chain=chain,
            employed=(_day(1, 7), _day(31, 7)),
            full_time_week_days=week,
        ),
        _insured(MonthPay(chain, quota, 0, _D(0))),
        (StretchQuota(_day(1, 7), _D(50)), StretchQuota(_day(16, 7), _D(100))),
    )
    assert room is not None
    assert (room.limit, room.days_left) == (_D(1300), 14)


def test_changed_daily_room_keeps_only_the_quotas_of_worked_days() -> None:
    """The injury holds July 31 at 100; the other 26 days keep 26 x 50.

    Even with a change of weekly hours, a daily rule leaves 1,450 - 1,300
    deductible. In a changed month the lone injury is the closing candidate.
    """
    terms = replace(
        month_terms(),
        pay_chain=replace(CHAIN, base=_D(1450)),
        hours_changes=((_day(1, 7), _D("0.5")), (_day(31, 7), _D(1))),
    )
    quota = DailyQuota(DailyDivisorMethod.BY_26, _D(26))
    stretches = (StretchQuota(_day(1, 7), _D(50)), StretchQuota(_day(31, 7), _D(100)))
    injury = WorkInjuryEvent(_day(30, 7), _day(31, 7))

    room = month_room(
        (injury,), terms, _insured(MonthPay(CHAIN, quota, 0, _D(0))), stretches
    )

    assert room == MonthRoom(_D(1450), _D(150), 26, False, last_leave=0)


def test_changed_hourly_room_uses_equivalent_days_at_the_closing_quota() -> None:
    """Twelve half-days plus eleven full days are 17 closing-day equivalents.

    The leave holds four half-days, so 15 equivalents remain. At the closing
    quota of 100, the floor of eight quotas exceeds 1,700 - 1,500.
    """
    method = DailyDivisorMethod.BY_HOURLY
    chain = replace(CHAIN, base=_D(1700))
    terms = replace(
        month_terms(method),
        pay_chain=chain,
        hours_changes=((_day(1, 7), _D("0.5")), (_day(17, 7), _D(1))),
    )
    quota = DailyQuota(method, _D(160), _D(8))
    insured = _insured(MonthPay(chain, quota, 0, _D(0)))
    stretches = (
        StretchQuota(_day(1, 7), _D(50)),
        StretchQuota(_day(9, 7), _D(75)),
        StretchQuota(_day(17, 7), _D(100)),
    )

    room = month_room((_parental(1, 6),), terms, insured, stretches)

    assert room == MonthRoom(_D(1700), _D(800), _D(15), False, last_leave=0)


@pytest.mark.parametrize(("pay", "closing_quota"), [(1500, None), (1490, 90)])
def test_days_before_hire_consume_part_of_the_half_month_floor(
    pay: int, closing_quota: int | None
) -> None:
    """July has 23 weekdays; five before hire leave six of its eleven half quotas.

    Without a change six at 100 dominate 1,500 - 10 x 100. With a pay
    change after the leave, six at 100 dominate 1,490 - 10 x 90 as well.
    """
    method = DailyDivisorMethod.BY_HOURLY
    terms = replace(
        month_terms(method, part_month_less_hours=True),
        employed=(_day(8, 7), _day(31, 7)),
        pay_chain=replace(CHAIN, base=_D(pay)),
    )
    quota = DailyQuota(method, _D(160), _D(8))
    insured = _insured(MonthPay(replace(CHAIN, base=_D(2000)), quota, 0, _D(0)))
    stretches = (
        ()
        if closing_quota is None
        else (
            StretchQuota(_day(8, 7), _D(100)),
            StretchQuota(_day(20, 7), _D(closing_quota)),
        )
    )

    room = month_room((_parental(8, 17),), terms, insured, stretches)

    assert room == MonthRoom(_D(pay), _D(600), _D(10), False, last_leave=0)


@pytest.mark.parametrize(
    ("taken", "limit", "amount", "warns"),
    [(1200, 1300, 100, True), (1200, 1500, None, True), (1000, 1100, 100, False)],
)
def test_unstated_part_time_hours_warn_when_total_deductions_exceed_half(
    taken: int, limit: int, amount: int | None, *, warns: bool
) -> None:
    """Four hours at 5,200 / 168 cost 123.81 before the limit and after other leave.

    This crosses half of 2,600 when 1,200 has been posted, whether the 123.81
    fits the room or is capped at 100; with 1,000 posted it does not cross half.
    """
    terms = replace(
        month_terms(DailyDivisorMethod.BY_HOURLY),
        chain=replace(CHAIN, base=_D(5200)),
        part_time=True,
        day_share=_D("0.5"),
    )
    room = MonthRoom(_D(2600), _D(limit), 1, False, taken=_D(taken))
    events = (_sick(1, 15), AbsenceEvent(_day(16, 7), _D(4)))

    deductions = rest_deductions(events, terms, room, lambda _: terms)

    assert set(deductions) == {1}
    found = deductions[1]
    assert found.amount == (None if amount is None else _D(amount))
    if warns:
        assert found.notice is not None
        assert (found.notice.code, found.notice.status) == (
            "part_time_day_hours_taken_as_even",
            CalculationStatus.PROVISIONAL,
        )
    else:
        assert found.notice is None


def test_covered_room_deducts_the_same_fraction_of_benefits_in_kind() -> None:
    """Half of 2,600 cash remains, so the absence deducts half of 80 in kind."""
    contract = load_ccnl("lavoro-domestico-convivente")
    board = next(a for a in contract.levels[0].fixed_allowances if a.in_kind)
    terms = replace(
        month_terms(),
        ccnl=contract,
        pay_chain=replace(CHAIN, allowances=((board, _D(80)),)),
    )
    room = MonthRoom(_D(2600), _D(2600), 0, True, taken=_D(1300))
    event = days_off(16, 31, 14, unpaid=True)

    found = rest_deductions((_sick(1, 15), event), terms, room, lambda _: terms)

    assert found[1].in_kind == _D(40)
