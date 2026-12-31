"""The events of a run checked against the employment they belong to.

An event the employment does not hold would book pay the worker is not
owed: two settlements of the same TFR, a settlement before the termination
it settles, overtime or an absence on a day before the hire or after the
end, a day of paternity leave in two events.  The request refuses them at
construction.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.inputs import PaternityLeaveEvent
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.violence.inputs import (
    GenderViolenceLeaveEvent,
)
from italian_payroll_engine.compensation.board.live_in.validators import live_in_errors
from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.compensation.polling_duty.validators import (
    polling_duty_errors,
)
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.study.inputs import StudyPermitEvent
from italian_payroll_engine.leave.study.validators import study_permit_errors
from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent
from italian_payroll_engine.severance.advance.validators import tfr_advance_errors
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.variable_pay.crew.inputs import AbsentTeammateEvent
from italian_payroll_engine.variable_pay.piecework.inputs import PieceworkEvent
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.presence.inputs import PresenceWorkEvent
from italian_payroll_engine.working_time.standby.inputs import StandbyEvent

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from datetime import date

    from italian_payroll_engine.balance.termination.models import TerminationState
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = [
    "WORK_DAY_EVENTS",
    "event_errors",
    "once_per_employment_errors",
    "paternity_errors",
    "repeated_paternity_errors",
    "settled_errors",
    "shared_day_errors",
]

#: Events of work done or not done on a day: a day outside the employment
#: has no work.  Arrears, bonuses, a notice act and the like may be dated
#: apart from the days of work and are not checked here.
WORK_DAY_EVENTS = (
    AbsenceEvent,
    HardshipWorkEvent,
    HolidayWorkEvent,
    LeaveTakenEvent,
    NightShiftEvent,
    OvertimeEvent,
    PieceworkEvent,
    AbsentTeammateEvent,
    PresenceWorkEvent,
    ShiftWorkEvent,
    StandbyEvent,
    StudyPermitEvent,
    TravelAllowanceEvent,
)


def _settlement_errors(
    events: tuple[object, ...], employment: EmploymentPeriod | None
) -> Iterator[str]:
    settlements = [e for e in events if isinstance(e, TerminationTFREvent)]
    if len(settlements) > 1:
        yield (
            f"{len(settlements)} TerminationTFREvent in one run: an employment is "
            "settled once, state the settlement once"
        )
    if employment is None:
        return
    for event in settlements:
        if employment.ended_on is None:
            yield (
                f"TerminationTFREvent of {event.event_date}: the employment has no "
                "end (EmploymentPeriod.ended_on), so there is no TFR to settle"
            )
        elif event.event_date != employment.ended_on:
            yield (
                f"TerminationTFREvent of {event.event_date}: the employment ends on "
                f"{employment.ended_on}; the settlement is dated on the end, even "
                "when paid later"
            )


def _work_day_errors(
    events: tuple[object, ...], employment: EmploymentPeriod | None
) -> Iterator[str]:
    if employment is None:
        return
    first, last = employment.started_on, employment.ended_on
    for event in events:
        if not isinstance(event, WORK_DAY_EVENTS):
            continue
        day = event.event_date
        if day < first or (last is not None and day > last):
            yield (
                f"{type(event).__name__} of {day} is outside the employment "
                f"({first} to {last}): no work is owed on that day"
            )


#: The span of one paternity leave: two months before the birth to five after
#: (art. 27-bis c. 1 D.Lgs. 151/2001); two births cannot fall in it.
_LEAVE_SPAN_DAYS = 214


def paternity_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Return why the paternity events of a run or a plan do not chain.

    The same event repeated in the runs of its months counts once.  Events
    whose first days fall within one leave span are parts of one leave: a
    later part counts the days of the earlier ones in ``days_taken_before``,
    and no day is in two parts.

    Returns:
        One reason per part that does not count the parts before it or
        shares a day with them; empty when they chain.
    """
    leaves = sorted(
        {e for e in events if isinstance(e, PaternityLeaveEvent)},
        key=lambda e: (e.days[0], e.days_taken_before),
    )
    errors: list[str] = []
    seen: set[date] = set()
    counted, first = 0, None
    for event in leaves:
        if first is None or (event.days[0] - first).days > _LEAVE_SPAN_DAYS:
            seen, counted, first = set(), 0, event.days[0]
        if counted and event.days_taken_before < counted:
            errors.append(
                f"PaternityLeaveEvent of {event.event_date}: an earlier part of the "
                f"leave holds {counted} day(s), and days_taken_before "
                f"states {event.days_taken_before}; a part counts the days before it"
            )
        counted = event.days_taken_before + len(event.days)
        twice = sorted(seen.intersection(event.days))
        if twice:
            errors.append(
                f"PaternityLeaveEvent of {event.event_date}: {len(twice)} day(s) "
                f"from {twice[0]} are in another paternity event; a day of leave "
                "is paid once"
            )
        seen.update(event.days)
    return tuple(errors)


#: Events an employment holds once: its TFR is settled once and its
#: termination has one notice, whichever run states them.
_ONCE_PER_EMPLOYMENT = (
    (TerminationTFREvent, "an employment is settled once"),
    (NoticeIndemnityEvent, "a termination has one notice"),
)


def once_per_employment_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Return why the runs of a plan state a settlement or a notice twice.

    Counted as listed, not as a set: two equal copies stated in two runs
    are the double payment this refuses.

    Returns:
        One reason per kind of event stated more than once; empty otherwise.
    """
    stated = tuple(events)
    errors: list[str] = []
    for kind, why in _ONCE_PER_EMPLOYMENT:
        count = sum(isinstance(e, kind) for e in stated)
        if count > 1:
            errors.append(
                f"{count} {kind.__name__} in the runs of the plan: {why}, "
                "state it in one run"
            )
    return tuple(errors)


def settled_errors(
    events: Iterable[object], state: TerminationState
) -> tuple[str, ...]:
    """Return why a run states a settlement or a notice a closed run paid.

    Returns:
        One reason per kind of event the opening state names the run of:
        the TFR is settled once and the notice indemnity paid once, across
        the calls of the employment too.
    """
    paid = (
        (TerminationTFREvent, state.tfr_settled_by, "settled the TFR"),
        (TfrAdvanceEvent, state.tfr_settled_by, "settled the TFR"),
        (NoticeIndemnityEvent, state.notice_paid_by, "paid the notice indemnity"),
    )
    stated = tuple(events)
    return tuple(
        f"{kind.__name__} in a run after run {run} {what} of the employment: "
        "it is paid once"
        for kind, run, what in paid
        if run is not None and any(isinstance(e, kind) for e in stated)
    )


def repeated_paternity_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Return why one run states the same paid leave more than once.

    Every event of a run is paid, so two equal copies of a paternity or a
    gender-violence leave, or of a recall, pay the days twice.  Across runs,
    the same event repeated in the months of one leave is legitimate and
    checked by :func:`paternity_errors` and :func:`shared_day_errors`.

    Returns:
        One reason per event stated more than once in the run.
    """
    leaves = [
        e
        for e in events
        if isinstance(
            e, PaternityLeaveEvent | GenderViolenceLeaveEvent | MilitaryRecallEvent
        )
    ]
    repeated = [e for i, e in enumerate(leaves) if e in leaves[:i]]
    return tuple(
        f"{type(e).__name__} of {e.event_date} is stated twice in one run: "
        "a day of leave is paid once"
        for e in dict.fromkeys(repeated)
    )


def shared_day_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Return why two gender-violence leaves, or two recalls, share a day.

    The same event repeated in the runs of its months counts once; two
    different events of a kind with a common day pay it twice.

    Returns:
        One reason per event holding a day of an earlier one of its kind;
        empty otherwise.
    """
    errors: list[str] = []
    for kind in (GenderViolenceLeaveEvent, MilitaryRecallEvent):
        seen: set[date] = set()
        for event in sorted(
            {e for e in events if isinstance(e, kind)}, key=lambda e: e.started_on
        ):
            days = _days_of(event)
            twice = sorted(seen.intersection(days))
            if twice:
                errors.append(
                    f"{kind.__name__} of {event.event_date}: {len(twice)} day(s) "
                    f"from {twice[0]} are in another such event; a day of "
                    "leave is paid once"
                )
            seen.update(days)
    return tuple(errors)


def _days_of(event: GenderViolenceLeaveEvent | MilitaryRecallEvent) -> frozenset[date]:
    if isinstance(event, GenderViolenceLeaveEvent):
        return frozenset(event.all_days)
    return absence_days(event.started_on, event.ended_on)


def reinstatement_overlap_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Reject intersecting spans of backpay in the same run.

    Returns:
        A reason for each overlapping pair.
    """
    spans = sorted(
        (e for e in events if isinstance(e, ReinstatementBackpayEvent)),
        key=lambda e: e.first_day,
    )
    errors: list[str] = []
    latest = None
    for event in spans:
        if latest is not None and event.first_day <= latest:
            errors.append(
                f"ReinstatementBackpayEvent of {event.event_date}: "
                f"{event.first_day} overlaps a preceding span ending {latest}"
            )
        latest = max(latest, event.last_day) if latest is not None else event.last_day
    return tuple(errors)


def event_errors(
    events: tuple[object, ...], employment: EmploymentPeriod | None
) -> tuple[str, ...]:
    """Return why the events of a run do not fit its employment.

    Args:
        events: The events of the run.
        employment: The employment period, ``None`` when not tracked.

    Returns:
        One reason per event that does not fit, empty when all fit.
    """
    return (
        *_settlement_errors(events, employment),
        *_work_day_errors(events, employment),
        *repeated_paternity_errors(events),
        *paternity_errors(events),
        *shared_day_errors(events),
        *reinstatement_overlap_errors(events),
        *live_in_errors(events),
        *tfr_advance_errors(events, employment),
        *polling_duty_errors(events, employment),
        *study_permit_errors(events),
    )
