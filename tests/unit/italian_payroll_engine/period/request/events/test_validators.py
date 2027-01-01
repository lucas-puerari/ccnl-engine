"""Events that do not fit the employment are refused (review M01-M04)."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.inputs import PaternityLeaveEvent
from italian_payroll_engine.balance.termination.models import TerminationState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import (
    ArrearsEvent,
    OvertimeEvent,
    OvertimeKind,
    PollingDutyEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    Permanent,
    PriorYearTaxFacts,
    TerminationCause,
)
from italian_payroll_engine.period.request.events.validators import (
    WORK_DAY_EVENTS,
    event_errors,
    once_per_employment_errors,
    paternity_errors,
    settled_errors,
)
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent

_HIRED = date(2026, 1, 16)


def _input(
    *events: WorkEvent, ended: date | None = None, month: int = 1
) -> PeriodInput:
    period = (
        EmploymentPeriod(_HIRED)
        if ended is None
        else EmploymentPeriod(_HIRED, ended, TerminationCause.RESIGNATION, False)
    )
    return PeriodInput(
        run=PayrollRun.regular(2026, month),
        payment_date=date(2026, month, 27),
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=period,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=events),
    )


def _overtime(day: date) -> OvertimeEvent:
    return OvertimeEvent(day, Decimal(2), Decimal("12.00"), kind=OvertimeKind.WEEKDAY)


def test_one_settlement_per_run() -> None:
    """M01: a second copy of the settlement would pay the TFR twice."""
    end = date(2026, 1, 31)
    with pytest.raises(InvalidInputError, match="2 TerminationTFREvent in one run"):
        _input(TerminationTFREvent(end), TerminationTFREvent(end), ended=end)


def test_the_settlement_is_dated_on_the_end() -> None:
    """M02: a settlement on 31 January for an end on 28 February is refused."""
    with pytest.raises(InvalidInputError, match="ends on 2026-02-28"):
        _input(TerminationTFREvent(date(2026, 1, 31)), ended=date(2026, 2, 28))
    with pytest.raises(InvalidInputError, match="has no end"):
        _input(TerminationTFREvent(date(2026, 1, 31)))
    _input(TerminationTFREvent(date(2026, 1, 31)), ended=date(2026, 1, 31))


@pytest.mark.parametrize(
    ("event", "fits"),
    [
        (_overtime(date(2026, 1, 8)), False),
        (_overtime(date(2026, 1, 15)), False),
        (_overtime(date(2026, 1, 16)), True),
        (AbsenceEvent(date(2026, 1, 8), Decimal(8)), False),
        (AbsenceEvent(date(2026, 1, 20), Decimal(8)), True),
        (PollingDutyEvent((date(2026, 1, 11),)), False),
        (PollingDutyEvent((date(2026, 1, 18),)), True),
    ],
)
def test_dated_work_and_polling_duty_fall_in_the_employment(
    event: WorkEvent, fits: bool
) -> None:
    """M03: no overtime, absence or polling duty before the hire of 16 January."""
    errors = event_errors((event,), EmploymentPeriod(_HIRED))

    if fits:
        assert errors == ()
        _input(event)
    else:
        (error,) = errors
        assert f"{type(event).__name__} of {event.event_date}" in error
        assert "outside the employment" in error
        with pytest.raises(InvalidInputError, match="outside the employment"):
            _input(event)


def test_the_last_day_is_in_and_the_day_after_out() -> None:
    """Both ends of the employment are days of work."""
    end = date(2026, 1, 30)
    _input(_overtime(end), ended=end)
    with pytest.raises(InvalidInputError, match="outside the employment"):
        _input(_overtime(date(2026, 1, 31)), ended=end)


def test_arrears_may_be_dated_apart() -> None:
    """Arrears are not work of a day: they are not checked."""
    arrears = ArrearsEvent(date(2026, 1, 5), Decimal(100))
    assert event_errors((arrears,), EmploymentPeriod(_HIRED)) == ()
    assert OvertimeEvent in WORK_DAY_EVENTS


def test_without_an_employment_nothing_is_checked() -> None:
    """A request that tracks no employment has nothing to check against."""
    assert event_errors((_overtime(date(2026, 1, 8)),), None) == ()


def _paternity(*days: int, before: int = 0) -> PaternityLeaveEvent:
    return PaternityLeaveEvent(
        tuple(date(2026, 2, d) for d in days), days_taken_before=before
    )


def test_a_paternity_day_in_two_events_is_refused() -> None:
    """M04: the same 10 February in two parts of the leave would pay it twice."""
    assert event_errors((_paternity(9, 10), _paternity(11, 12, before=2)), None) == ()
    (error,) = event_errors((_paternity(9, 10), _paternity(10, 11, before=2)), None)
    assert "1 day(s) from 2026-02-10" in error
    (error,) = event_errors((_paternity(9), _paternity(9, before=1)), None)
    assert "2026-02-09" in error


def test_a_later_part_counts_the_earlier_ones() -> None:
    """M05: two parts of a run each starting from zero would pay 10 + 10 days."""
    (error,) = event_errors((_paternity(9, 10), _paternity(11, 12)), None)
    assert "holds 2 day(s), and days_taken_before states 0" in error
    assert event_errors((_paternity(11, 12, before=2), _paternity(9, 10)), None) == ()


@pytest.mark.parametrize(("gap", "same_leave"), [(214, True), (215, False)])
def test_paternity_parts_chain_through_the_last_day_of_the_span(
    gap: int, same_leave: bool
) -> None:
    """Only a gap greater than the 214-day span starts a new leave."""
    first_day = date(2026, 4, 2)
    first = PaternityLeaveEvent((first_day,))
    later = PaternityLeaveEvent((first_day + timedelta(days=gap),))

    errors = paternity_errors((first, later))

    if same_leave:
        (error,) = errors
        assert "holds 1 day(s), and days_taken_before states 0" in error
    else:
        assert errors == ()


def test_the_refusal_reaches_the_request() -> None:
    """The input is refused on construction, before any item."""
    with pytest.raises(InvalidInputError, match="paternity event"):
        _input(_paternity(9, 10), _paternity(10, before=2), month=2)


def _year_with(**periods: tuple[WorkEvent, ...]) -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(20000)),
        periods={int(m): PeriodFacts(events=e) for m, e in periods.items()},
    )


def _leave(month: int, *days: int, before: int = 0) -> PaternityLeaveEvent:
    return PaternityLeaveEvent(
        tuple(date(2026, month, d) for d in days), days_taken_before=before
    )


def test_a_plan_chains_the_parts_of_a_leave_across_months() -> None:
    """M05: six days in March and five in April are one leave of eleven days.

    The April part must count the six before it; the same event passed to the
    runs of both its months counts once; a leave nine months later is
    another birth.
    """
    with pytest.raises(InvalidInputError, match="holds 6 day"):
        _year_with(**{
            "3": (_leave(3, 2, 3, 4, 5, 6, 9),),
            "4": (_leave(4, 1, 2, 3, 6, 7),),
        })
    _year_with(**{
        "3": (_leave(3, 2, 3, 4, 5, 6, 9),),
        "4": (_leave(4, 1, 2, 3, 6, 7, before=6),),
    })
    spanning = PaternityLeaveEvent((
        date(2026, 3, 30),
        date(2026, 3, 31),
        date(2026, 4, 1),
    ))
    _year_with(**{"3": (spanning,), "4": (spanning,)})
    _year_with(**{"1": (_leave(1, 5, 6),), "11": (_leave(11, 2, 3),)})


_END = date(2026, 12, 31)


def _ended_year(**periods: tuple[WorkEvent, ...]) -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(
                date(2026, 1, 1), _END, TerminationCause.DISMISSAL, False
            ),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(20000)),
        periods={
            (int(k) if k.isdigit() else k.replace("_", "-")): PeriodFacts(events=e)
            for k, e in periods.items()
        },
    )


_TFR: WorkEvent = TerminationTFREvent(_END, Decimal(1000), Decimal("0.23"))
_NOTICE: WorkEvent = NoticeIndemnityEvent(date(2026, 12, 30))


@pytest.mark.parametrize(
    ("first", "second", "match"),
    [
        (_TFR, _TFR, "2 TerminationTFREvent"),
        (_TFR, TerminationTFREvent(_END), "2 TerminationTFREvent"),
        (_NOTICE, _NOTICE, "2 NoticeIndemnityEvent"),
        (_NOTICE, NoticeIndemnityEvent(date(2026, 12, 1)), "2 NoticeIndemnityEvent"),
    ],
)
def test_a_plan_settles_and_notices_a_termination_once(
    first: WorkEvent, second: WorkEvent, match: str
) -> None:
    """M22, M23: the ordinary run and the thirteenth cannot both state them."""
    with pytest.raises(InvalidInputError, match=match):
        _ended_year(**{"12": (first,), "2026_12_thirteenth": (second,)})


def test_one_settlement_and_one_notice_pass_in_two_runs() -> None:
    """A TFR and a notice are different events, each stated once."""
    _ended_year(**{"12": (_TFR,), "2026_12_thirteenth": (_NOTICE,)})


def test_a_run_pays_a_paternity_event_once() -> None:
    """M24: the same instance or an equal copy twice in one run is refused."""
    event = _paternity(9, 10)
    copy = _paternity(9, 10)
    for events in ((event, event), (event, copy)):
        (error,) = event_errors(events, None)
        assert error == (
            "PaternityLeaveEvent of 2026-02-09 is stated twice in one run: "
            "a day of leave is paid once"
        )
        with pytest.raises(InvalidInputError, match="stated twice in one run"):
            _input(*events, month=2)
        with pytest.raises(InvalidInputError, match="stated twice in one run"):
            _year_with(**{"2": events})


def test_a_leave_spanning_two_months_still_repeats_across_runs() -> None:
    """#2414: the same event in the runs of its two months stays valid."""
    spanning = PaternityLeaveEvent((date(2026, 3, 31), date(2026, 4, 1)))
    _year_with(**{"3": (spanning,), "4": (spanning,)})


def test_an_advance_on_the_tfr_belongs_to_the_employment() -> None:
    """Refused before the hire, after the end and after the run that settled it."""
    early = TfrAdvanceEvent(date(2026, 1, 10), Decimal(100))
    with pytest.raises(InvalidInputError, match="TfrAdvanceEvent of 2026-01-10"):
        _input(early)
    late = TfrAdvanceEvent(date(2026, 1, 28), Decimal(100))
    with pytest.raises(InvalidInputError, match="TfrAdvanceEvent of 2026-01-28"):
        _input(late, ended=date(2026, 1, 27))
    settled = TerminationState(tfr_settled_by=PayrollRunId(2026, 1, RunKind.REGULAR))
    (error,) = settled_errors((early,), settled)
    assert error.startswith("TfrAdvanceEvent in a run after run 2026-01-regular")


_DAY = date(2026, 3, 31)


def test_two_settlements_of_an_open_employment_are_each_explained() -> None:
    """Settled once, and there is no end to settle."""
    event = TerminationTFREvent(_DAY)
    no_end = (
        "TerminationTFREvent of 2026-03-31: the employment has no end "
        "(EmploymentPeriod.ended_on), so there is no TFR to settle"
    )

    errors = event_errors((event, event), EmploymentPeriod(date(2026, 1, 1)))

    assert errors == (
        (
            "2 TerminationTFREvent in one run: an employment is settled once, "
            "state the settlement once"
        ),
        no_end,
        no_end,
    )


def test_a_settlement_away_from_the_end_gives_the_end() -> None:
    """The settlement is dated on the end of the employment."""
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 4, 30))

    assert event_errors((TerminationTFREvent(_DAY),), period) == (
        (
            "TerminationTFREvent of 2026-03-31: the employment ends on 2026-04-30; "
            "the settlement is dated on the end, even when paid later"
        ),
    )


def test_work_before_the_hire_is_reported_even_after_an_arrears_event() -> None:
    """Arrears do not stop the check of later events for work before the hire."""
    arrears = ArrearsEvent(_DAY, Decimal(100))
    event = OvertimeEvent(_DAY, Decimal(2))

    assert event_errors((arrears, event), EmploymentPeriod(date(2026, 4, 1))) == (
        (
            "OvertimeEvent of 2026-03-31 is outside the employment (2026-04-01 "
            "to None): no work is owed on that day"
        ),
    )


def test_a_later_part_of_a_leave_that_repeats_days_is_explained_twice() -> None:
    """It neither counts the three days before it nor may pay them again."""
    first = PaternityLeaveEvent(tuple(date(2026, 2, d) for d in (9, 10, 11)))
    again = PaternityLeaveEvent(tuple(date(2026, 2, d) for d in (10, 11, 12)))

    assert paternity_errors((first, again)) == (
        (
            f"PaternityLeaveEvent of {again.event_date}: an earlier part of the "
            "leave holds 3 day(s), and days_taken_before states 0; a part counts "
            "the days before it"
        ),
        (
            f"PaternityLeaveEvent of {again.event_date}: 2 day(s) from 2026-02-10 "
            "are in another paternity event; a day of leave is paid once"
        ),
    )


def test_a_settlement_stated_in_two_runs_of_a_plan_is_refused() -> None:
    """One reason, with the count."""
    event = TerminationTFREvent(_DAY)

    assert once_per_employment_errors((event, event)) == (
        (
            "2 TerminationTFREvent in the runs of the plan: an employment is "
            "settled once, state it in one run"
        ),
    )
