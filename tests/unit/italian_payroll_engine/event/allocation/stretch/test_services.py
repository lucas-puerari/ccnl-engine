"""Dated event terms at a mid-month reduction of weekly hours."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.month.room.models import MonthRoom
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.allocation.stretch.services import (
    Part,
    by_stretch,
    changed_absences,
    changed_room,
    on_its_days,
    stretch_issues,
)
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.events import (
    AbsenceEvent,
    LeaveHours,
    NursingRestEvent,
    OvertimeEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource, WeeklyHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import (
    availability_terms,
    event_hourly_terms,
    standby_terms,
    stretch_terms,
    travel_terms,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessHistory
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def _day(day: int) -> date:
    return date(2026, 11, day)


# Signed 28 March 2024 agreement, p. 65, November 2026 level IV; two
# triennial increments at EUR 20.66 (art. 205). Art. 215 third element is
# left out when the existence of a provincial element has not been declared.
_COMPONENTS = (Decimal("1292.46"), Decimal("524.22"), 2 * Decimal("20.66"))
_CENT = Decimal("0.01")


@pytest.fixture
def changed() -> _EventHandlerCtx:
    """Build a month split by a reduction from full to half time.

    Returns:
        The event context before handling any events.
    """
    return _changed()


def _changed(
    end_level: str = "4", *, month: int = 11, end_hours: int = 20
) -> _EventHandlerCtx:
    """Start at Commercio level 4 and change terms on the 16th.

    Returns:
        The event context before any event is processed.
    """
    full, closing = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(end_hours))
    payment = date(2026, month, monthrange(2026, month)[1])
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, month),
        payment_date=payment,
        ccnl_id="commercio-confcommercio",
        level_code=end_level,
        employer=EmployerProfile(headcount=Headcount(20)),
        opening_state=PeriodState.zero(),
        full_time_weekly_hours=full,
        weekly_hours=closing,
        month_segments=(
            MonthSegment(date(2026, month, 1), "4", full),
            MonthSegment(date(2026, month, 16), end_level, closing),
        ),
        seniority=SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    handler = event_context(
        ctx.cp,
        payment,
        ctx.resolver,
        ctx.policy_context,
        FringeThreshold(Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"),
    )
    return replace(
        handler,
        evt_id="evt0",
        overtime_bands=CCNLOvertimeBands.of_run(ctx),
        hourly=event_hourly_terms(ctx),
        insured=insured_terms(ctx),
        sickness=sickness_terms(ctx),
        standby=standby_terms(ctx),
        availability=availability_terms(ctx),
        ccnl_travel=travel_terms(ctx),
        stretched=stretch_terms(ctx),
    )


@pytest.mark.parametrize(
    ("event", "parts"),
    [
        (
            SicknessEpisode("s", _day(13), _day(15)),
            (Part(_day(13), _day(15), False, True),),
        ),
        (
            SicknessEpisode("s", _day(13), _day(16)),
            (
                Part(_day(13), _day(15), False, False),
                Part(_day(16), _day(16), True, True),
            ),
        ),
        (
            SicknessEpisode("s", _day(16), _day(17)),
            (Part(_day(16), _day(17), False, True),),
        ),
        (
            WorkInjuryEvent(_day(14), _day(17)),
            (
                Part(_day(15), _day(15), False, False),
                Part(_day(16), _day(17), True, True),
            ),
        ),
        (WorkInjuryEvent(_day(16), _day(16)), (None,)),
    ],
)
def test_split_includes_change_day_but_omits_injury_day(
    changed: _EventHandlerCtx, event: WorkEvent, parts: tuple[Part | None, ...]
) -> None:
    """The cut is inclusive on the new side; the injury day is paid separately."""
    assert tuple(by_stretch(((2, event),), changed)) == tuple(
        (2, event, part) for part in parts
    )


def test_last_side_of_closing_sickness_takes_the_remainder(
    changed: _EventHandlerCtx,
) -> None:
    """Only the final side can reconcile to cash left, and it gets a dated ID."""
    event = SicknessEpisode("s", _day(1), _day(30))
    room = changed_room((event,), changed)
    assert room is not None
    assert room.covered
    assert room.days_left == 0
    assert room.last_leave == 0
    # 12 payable days before the 16th and 13 from it, in the Monday to Saturday divisor.
    assert room.pay == sum(
        (component * units / 25).quantize(_CENT, ROUND_HALF_UP)
        for component in _COMPONENTS
        for units in (Decimal(12), Decimal("6.5"))
    )
    first = on_its_days(
        changed, event, Part(_day(1), _day(15), False, False), room=room
    )
    # The full-time side has 12/26 of EUR 1,858, rounded to cents.
    remaining = room.after(Decimal("857.54"), hours=False)
    last = on_its_days(
        changed, event, Part(_day(16), _day(30), True, True), room=remaining
    )
    assert (first.evt_id, last.evt_id) == ("evt0", "evt0_from_16")
    assert first.sickness.employed == (_day(1), _day(15))
    assert last.sickness.employed == (_day(16), _day(30))
    assert first.insured is not None
    assert first.insured.pay is not None
    assert last.insured is not None
    assert last.insured.pay is not None
    assert first.insured.employed == (_day(1), _day(15))
    assert last.insured.employed == (_day(16), _day(30))
    assert not first.insured.pay.takes_rest
    assert last.insured.pay.takes_rest
    assert last.insured.pay.room == Decimal("517.38")


def test_later_sickness_part_keeps_already_counted_days(
    changed: _EventHandlerCtx,
) -> None:
    """The new stretch continues the certificate and the run's deduction count."""
    first = SicknessEpisode("s", _day(13), _day(15))
    event = SicknessEpisode("s", _day(13), _day(16))
    history = SicknessHistory((first,))
    # Friday and Saturday count toward the monthly deduction; Sunday does not.
    carried = replace(changed.sickness, history=history, counted=Decimal(2))
    dated = on_its_days(
        replace(changed, sickness=carried),
        event,
        Part(_day(16), _day(16), True, True),
    )
    assert dated.sickness.history == history
    assert dated.sickness.counted == Decimal(2)


@pytest.mark.parametrize(("day", "weekly_share"), [(15, "1"), (16, "0.5"), (17, "0.5")])
def test_polling_duty_uses_dated_monthly_pay(
    changed: _EventHandlerCtx, day: int, weekly_share: str
) -> None:
    """The dated terms carry the pay of the level, prorated by weekly hours."""
    event = PollingDutyEvent((_day(day),), compensatory_rest=False)
    dated = on_its_days(changed, event, None)
    assert dated.polling_duty is not None
    assert dated.polling_duty.monthly == sum(_COMPONENTS) * Decimal(weekly_share)
    assert dated.polling_duty.divisor == 26
    assert dated.hourly.pay_chain == changed.hourly.pay_chain


def test_split_issues_keep_first_occurrence(changed: _EventHandlerCtx) -> None:
    """Keep one copy of each repeated blocker without reordering other issues."""
    missing_base = CalculationIssue(
        "sickness_inps_base_unknown",
        "State the episode INPS base.",
        CalculationStatus.INCOMPLETE,
        fact="inps_base",
    )
    other = CalculationIssue(
        "impatriati_minor_child_unknown",
        "State the minor child status.",
        CalculationStatus.INCOMPLETE,
        fact="minor_child",
    )
    repeated = [missing_base, other, replace(missing_base)]
    unique = stretch_issues(changed, repeated)
    assert [(issue.code, issue.blocks) for issue in unique] == [
        ("sickness_inps_base_unknown", True),
        ("impatriati_minor_child_unknown", True),
    ]
    assert stretch_issues(replace(changed, stretched=None), repeated) == repeated


def test_hourly_overtime_is_not_split_into_suspension_parts(
    changed: _EventHandlerCtx,
) -> None:
    """A dated overtime event stays whole even in a month of changing terms."""
    overtime = OvertimeEvent(_day(16), Decimal(2))
    assert tuple(by_stretch(((0, overtime),), changed)) == ((0, overtime, None),)


def test_event_uses_work_rules_and_pay_in_force_on_its_date() -> None:
    """Before the promotion and hours cut, event terms use full-time level 4."""
    ctx = _changed("Q")
    dated = on_its_days(ctx, OvertimeEvent(_day(13), Decimal(2)), None)
    # Commercio art. 149: 15% for weekday hours 41 to 48; the level Q
    # bands do not include this one.
    assert {
        band.code: band.rate.value_at(_day(13))
        for band in dated.overtime_bands.bands
        if band.code == "OT_DIURNO"
    } == {"OT_DIURNO": Decimal("0.15")}
    assert dated.standby is not None
    assert dated.standby.level_code == "4"
    assert dated.availability is not None
    assert dated.availability.monthly_pay == sum(_COMPONENTS)
    assert dated.ccnl_travel is not None
    assert dated.ccnl_travel.monthly_pay == sum(_COMPONENTS)


def test_absence_keeps_run_wide_holiday_pay_and_deduction(
    changed: _EventHandlerCtx,
) -> None:
    """Dated pay does not erase the holiday or the amount allocated by the run."""
    event = AbsenceEvent(_day(16), Decimal(4), end_date=_day(30), working_days=13)
    # The event's share of EUR 60 left after the other suspensions.
    hold = MonthDeduction(Decimal(30), False, Decimal("1374.92"), 1, rest=True)
    dated = on_its_days(
        replace(changed, hourly=replace(changed.hourly, deduction=hold)), event, None
    )
    # All Saints' Day falls on Sunday in November 2026.
    assert dated.hourly.holiday_paid is True
    assert dated.hourly.deduction == hold


def test_absence_ignores_sunday_and_weights_its_full_time_tariff_by_hours() -> None:
    """Two payable days touch the change: Saturday full time, Monday half time."""
    ctx = _changed("3")
    absence = AbsenceEvent(_day(14), Decimal(8), end_date=_day(16), working_days=2)
    terms = on_its_days(ctx, absence, None).hourly
    assert terms.chain is not None
    # The full-time hourly tariff uses full-time pay, weighted 2:1 by
    # actual working time and rounded per stretch. Signed table, p. 65.
    older = (Decimal("1292.46") * 2 / 3).quantize(_CENT, ROUND_HALF_UP)
    newer = (Decimal("1494.41") / 3).quantize(_CENT, ROUND_HALF_UP)
    assert terms.chain.base == older + newer
    assert terms.level_code == "3"
    assert terms.pay_chain == ctx.hourly.pay_chain


def test_unpaid_absences_share_the_full_month_remainder(
    changed: _EventHandlerCtx,
) -> None:
    """Equal calendar spans of an entirely unpaid month divide its residual equally."""
    absences = (
        AbsenceEvent(
            _day(1), Decimal(8), end_date=_day(15), working_days=12, no_pay_due=True
        ),
        AbsenceEvent(
            _day(16), Decimal(4), end_date=_day(30), working_days=13, no_pay_due=True
        ),
    )
    room = changed_room(absences, changed)
    assert room is not None
    assert room.covered
    expected_month_pay = sum(
        (component * units / 25).quantize(_CENT, ROUND_HALF_UP)
        for component in _COMPONENTS
        for units in (Decimal(12), Decimal("6.5"))
    )
    deductions = changed_absences(absences, changed, room)
    assert {index: hold.amount for index, hold in deductions.items()} == {
        0: expected_month_pay / 2,
        1: expected_month_pay / 2,
    }
    assert all(hold.rest for hold in deductions.values())


def test_a_shared_partial_room_is_split_by_each_absence_at_its_date(
    changed: _EventHandlerCtx,
) -> None:
    """The two one-day claims on EUR 60 remaining have quotas in a 2:1 ratio."""
    before = AbsenceEvent(_day(12), Decimal(8), working_days=1)
    after = AbsenceEvent(_day(19), Decimal(4), working_days=1)
    room = MonthRoom(
        pay=Decimal("1374.92"),
        limit=Decimal(1200),
        days_left=1,
        covered=False,
        taken=Decimal(1140),
    )
    found = changed_absences((before, after), changed, room)
    owed = Decimal(1200 - 1140)
    assert {index: hold.amount for index, hold in found.items()} == {
        0: owed * 2 / 3,
        1: owed / 3,
    }
    assert all(hold.rest and not hold.whole_month for hold in found.values())


def test_month_room_reserves_the_highest_worked_day_quota(
    changed: _EventHandlerCtx,
) -> None:
    """The one quota kept under the Commercio rule is a full-time day's pay."""
    room = changed_room((SicknessEpisode("s", _day(16), _day(16)),), changed)
    expected_pay = sum(
        (
            (component * units / 25).quantize(_CENT, ROUND_HALF_UP)
            for component in _COMPONENTS
            for units in (Decimal(12), Decimal("6.5"))
        ),
        Decimal(0),
    )
    full_day = sum(_COMPONENTS, Decimal(0)) / 26
    assert room is not None
    assert room.limit == (expected_pay - full_day).quantize(_CENT, ROUND_HALF_UP)


@pytest.mark.parametrize(
    ("event", "expected_cap"),
    [
        # Cash left: 1,374.92 of pay - 1,200 already taken = 174.92.
        (SicknessEpisode("s", _day(16), _day(16)), Decimal("174.92")),
        # Pay reserved for the worked day: 1,300 limit - 1,200 taken = 100.
        (
            ParentalLeaveEvent(
                _day(16), _day(16), _day(1), ParentalLeaveTaken(0, 0, 0)
            ),
            Decimal(100),
        ),
        # Hourly rest has no daily cap.
        (NursingRestEvent((LeaveHours(_day(16), Decimal(1)),), _day(1)), None),
    ],
)
def test_partial_month_caps_daily_suspensions_but_not_hourly_rest(
    changed: _EventHandlerCtx, event: WorkEvent, expected_cap: Decimal | None
) -> None:
    """Sickness can use cash left; unpaid leave must reserve pay for worked days."""
    room = MonthRoom(
        pay=Decimal("1374.92"),
        limit=Decimal(1300),
        days_left=1,
        covered=False,
        taken=Decimal(1200),
    )
    dated = on_its_days(
        changed, event, Part(_day(16), _day(16), False, True), room=room
    )
    assert dated.insured is not None
    assert dated.insured.pay is not None
    assert dated.insured.pay.room == expected_cap


@pytest.mark.parametrize(
    ("closing_hours", "first_share", "second_share"),
    [
        # Closing pay at 24/40: 896.65 + 316.74 + 26.34 = 1,239.73.
        # Month: 622.30 + 464.93 + 252.40 + 164.24 + 19.89 + 13.66 = 1,537.42.
        # Cap: 1,537.42 - 1,239.73 / 26 = 1,489.74. Quotas by date are half of
        # 1,858.00 and of 1,239.73: 929.00 and 619.87.
        # Second: 1,489.74 x 619.87 / 1,548.87 = 596.21; first: the rest, 893.53.
        (24, "893.53", "596.21"),
        # Closing pay at 40/40: 1,494.41 + 527.90 + 43.90 = 2,066.21.
        # Month: 622.30 + 774.88 + 252.40 + 273.73 + 19.89 + 22.76 = 1,965.96.
        # Cap: 1,965.96 - 1,965.96 / 26 = 1,890.35. Equal undated quotas:
        # second 1,890.35 / 2 = 945.18; the first takes the residual, 945.17.
        (40, "945.17", "945.18"),
    ],
)
def test_absence_cap_without_room_dates_quotas_only_when_hours_change(
    closing_hours: int, first_share: str, second_share: str
) -> None:
    """Share the cap by dated quotas for an hours change, and run quotas otherwise.

    Signed 28 March 2024 agreement, p. 65 and art. 205. Level IV until the
    15th: 1,292.46 + 524.22 + 41.32 = 1,858.00. Level III from the 16th:
    1,494.41 + 527.90 + 43.90, at the closing hours. Each component is
    13/27 of the first and 14/27 of the second, rounded on its own: December
    has 27 payable days and the 31st is the only one not held.
    """
    ctx = _changed("3", month=12, end_hours=closing_hours)
    first, change, last = (date(2026, 12, day) for day in (1, 16, 31))
    events = (
        AbsenceEvent(first, Decimal(104), end_date=date(2026, 12, 15), working_days=13),
        AbsenceEvent(
            change,
            Decimal(13 * closing_hours) / 5,
            end_date=date(2026, 12, 30),
            working_days=13,
        ),
    )
    assert ctx.hourly.employed == (first, last)
    assert {
        i: hold.amount for i, hold in changed_absences(events, ctx, None).items()
    } == {0: Decimal(first_share), 1: Decimal(second_share)}
