"""Months of effective service of an entry level (Portieri C4 1° impiego).

Tabella C note (PDF p. 11): the entry rate is due "per un periodo massimo di
12 mesi di effettivo servizio".  A worker hired on 1 August 2025 completes
them on 31 July 2026 when absent on no day: July 2026 pays 1290.52, August
1512.61.  Each day not of effective service moves the end one day later.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.absences.rules import (
    daily_hours,
    run_absences,
)
from italian_payroll_engine.compensation.entry.service.rules import (
    Absences,
    months_later,
    past_service,
    service_end,
)
from italian_payroll_engine.compensation.entry.transition.rules import (
    transitioned_level,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    ExtraordinaryLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    Permanent,
    WeeklyHours,
)


def _days(first: date, count: int) -> tuple[date, ...]:
    return tuple(first + timedelta(days=n) for n in range(count))


def _absence(first: date, last: date, working_days: int) -> AbsenceEvent:
    return AbsenceEvent(
        event_date=first,
        end_date=last,
        hours=Decimal(8 * working_days),
        working_days=working_days,
        hourly_rate=Decimal(8),
    )


@pytest.mark.parametrize(
    ("start", "months", "end"),
    [
        (date(2025, 8, 1), 12, date(2026, 8, 1)),
        (date(2026, 1, 31), 1, date(2026, 2, 28)),
        (date(2028, 2, 29), 12, date(2029, 2, 28)),
        (date(2025, 11, 30), 3, date(2026, 2, 28)),
        (date(2025, 12, 15), 1, date(2026, 1, 15)),
    ],
)
def test_months_later_keeps_the_day_or_the_month_end(
    start: date, months: int, end: date
) -> None:
    """The same day of the month, the last day of a shorter month."""
    assert months_later(start, months) == end


def test_service_end_without_absence_is_the_calendar_end() -> None:
    """No absent day: twelve calendar months."""
    assert service_end(date(2025, 8, 1), 12, Absences()) == date(2026, 8, 1)


def test_absent_days_push_the_end() -> None:
    """Ten absent days, repeated or not, move the end ten days."""
    days = _days(date(2026, 2, 2), 10)
    absent = Absences(frozenset(days))
    assert service_end(date(2025, 8, 1), 12, absent) == date(2026, 8, 11)


def test_days_inside_the_extension_push_it_further() -> None:
    """Absent 1-5 August: the extension of 2 days reaches them (fixed point)."""
    days = (date(2026, 7, 30), date(2026, 7, 31), *_days(date(2026, 8, 1), 5))
    assert service_end(date(2025, 8, 1), 12, Absences(frozenset(days))) == date(
        2026, 8, 8
    )


def test_days_after_the_end_and_before_the_hire_do_not_count() -> None:
    """A day before the hire or after the end moves nothing."""
    days = (date(2025, 7, 31), date(2026, 8, 2))
    assert service_end(date(2025, 8, 1), 12, Absences(frozenset(days))) == date(
        2026, 8, 1
    )


def test_day_on_the_end_counts_once_reached() -> None:
    """An absence on the calendar end day is reached by one earlier day."""
    days = (date(2026, 7, 31), date(2026, 8, 1))
    assert service_end(date(2025, 8, 1), 12, Absences(frozenset(days))) == date(
        2026, 8, 3
    )


@pytest.mark.parametrize(
    ("competence", "past"),
    [
        (date(2026, 7, 1), False),
        (date(2026, 8, 1), True),
        (date(2026, 9, 1), True),
    ],
)
def test_the_month_holding_the_end_is_past_service(
    competence: date, past: bool
) -> None:
    """End 1 August: July is still entry, August is not."""
    assert past_service(date(2025, 8, 1), 12, Absences(), competence) is past


def test_end_on_the_last_day_makes_the_month_past_service() -> None:
    """End 31 July: July holds it and pays the target level."""
    assert past_service(date(2025, 7, 31), 12, Absences(), date(2026, 7, 1))


def test_run_absences_count_the_days_not_of_effective_service() -> None:
    """Extraordinary leave and whole-day unpaid absences only.

    Sickness, injury, maternity, paternity and parental leave are service
    (art. 2110 c. 3 c.c., art. 22 c. 3 and art. 29 c. 1 D.Lgs. 151/2001).
    """
    events = (
        SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 3)),
        MaternityLeaveEvent(date(2026, 4, 1), date(2026, 4, 2)),
        ExtraordinaryLeaveEvent(date(2026, 4, 10), date(2026, 4, 10)),
        WorkInjuryEvent(date(2026, 5, 4), date(2026, 5, 4)),
        PaternityLeaveEvent((date(2026, 6, 1),)),
        _absence(date(2026, 6, 8), date(2026, 6, 9), 2),
        AbsenceEvent(
            event_date=date(2026, 6, 15), hours=Decimal(8), suspends_accrual=True
        ),
        AbsenceEvent(event_date=date(2026, 6, 16), hours=Decimal(8), no_pay_due=True),
        AbsenceEvent(event_date=date(2026, 6, 17), hours=Decimal(4)),
        AbsenceEvent(
            event_date=date(2026, 6, 18), hours=Decimal(4), suspends_accrual=False
        ),
        LeaveTakenEvent.__new__(LeaveTakenEvent),
    )
    assert run_absences(events) == {
        date(2026, 4, 10),
        date(2026, 6, 8),
        date(2026, 6, 9),
        date(2026, 6, 15),
        date(2026, 6, 16),
    }


def test_transition_without_the_days_keeps_the_level() -> None:
    """Only the run that knows the days resolves the level."""
    agreement = load_ccnl("portieri-fabbricati-confedilizia")
    entry = agreement.level_by_code("C4_PRIMO_IMPIEGO")
    assert (
        transitioned_level(
            agreement,
            entry,
            Permanent(),
            date(2026, 9, 1),
            None,
            hired_on=date(2025, 8, 1),
        ).code
        == "C4_PRIMO_IMPIEGO"
    )
    assert (
        transitioned_level(
            agreement,
            entry,
            Permanent(),
            date(2026, 9, 1),
            None,
            hired_on=date(2025, 8, 1),
            absent=Absences(),
        ).code
        == "C4"
    )


def test_hours_add_up_to_days_at_the_daily_hours() -> None:
    """20 hours at 8 a day: two days, the remaining 4 hours none."""
    absent = Absences(
        hours=((date(2026, 2, 2), Decimal(12)), (date(2026, 2, 3), Decimal(8)))
    )
    assert absent.before(date(2025, 8, 1), date(2026, 8, 1)) == 2
    assert service_end(date(2025, 8, 1), 12, absent) == date(2026, 8, 3)


def test_hours_on_an_absent_day_are_not_counted_twice() -> None:
    """A day absent in full counts once, its hours are ignored."""
    day = date(2026, 2, 2)
    absent = Absences(days=frozenset({day}), hours=((day, Decimal(8)),))
    assert absent.before(date(2025, 8, 1), date(2026, 8, 1)) == 1


def test_hours_outside_the_range_do_not_count() -> None:
    """Hours before the hire or from the end on move nothing."""
    absent = Absences(
        hours=((date(2025, 7, 31), Decimal(8)), (date(2026, 8, 1), Decimal(8)))
    )
    assert absent.before(date(2025, 8, 1), date(2026, 8, 1)) == 0


@pytest.mark.parametrize(
    ("weekly", "days", "expected"),
    [
        (None, None, Decimal(8)),
        (Decimal(30), None, Decimal(6)),
        (None, 6, Decimal(40) / Decimal(6)),
    ],
)
def test_daily_hours_of_the_worker(
    weekly: Decimal | None, days: int | None, expected: Decimal
) -> None:
    """The stated week, else the 173-hour divisor (40 a week), over 5 or 6 days."""
    agreement = load_ccnl("portieri-fabbricati-confedilizia")
    level = agreement.level_by_code("C4_PRIMO_IMPIEGO")
    employment = Employment(
        ccnl_id="portieri-fabbricati-confedilizia",
        level_code="C4_PRIMO_IMPIEGO",
        contract_type=Permanent(),
        weekly_hours=None if weekly is None else WeeklyHours(weekly),
        full_time_weekly_hours=None if weekly is None else WeeklyHours(Decimal(40)),
        full_time_week_days=days,
    )
    request = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=employment,
        employer=EmployerProfile(headcount=Headcount(1)),
    ).calculation_request()
    assert daily_hours(request, agreement, level, date(2026, 1, 1)) == expected
