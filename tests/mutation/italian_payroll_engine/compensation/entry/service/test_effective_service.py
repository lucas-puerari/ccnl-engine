"""Months of effective service of an entry level (Portieri C4 1° impiego).

Tabella C note (PDF p. 11): the entry rate is due "per un periodo massimo di
12 mesi di effettivo servizio".  A worker hired on 1 August 2025 completes
them on 31 July 2026 when absent on no day: July 2026 pays 1290.52, August
1512.61.  Each day not of effective service moves the end one day later.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.absences.rules import (
    daily_hours,
    entry_absence_days,
    known_absences,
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
from italian_payroll_engine.errors import InvalidInputError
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
    EmploymentPeriod,
    InpsBaseYtd,
    OpeningBalances,
    PeriodState,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.integration.italian_payroll_engine.withholding.builders import paid_before
from tests.mutation.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ENGINE = PayrollEngine.bundled()
_ENTRY, _C4 = Decimal("1290.52"), Decimal("1512.61")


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


def _run(
    month: int,
    hired: date | None = date(2025, 8, 1),
    events: tuple[object, ...] = (),
    opening: PeriodState | None = None,
    level: str = "C4_PRIMO_IMPIEGO",
) -> PeriodResult:
    request = PeriodInput(
        run=PayrollRun.regular(2026, month),
        payment_date=date(2026, month, 27),
        employment=Employment(
            ccnl_id="portieri-fabbricati-confedilizia",
            level_code=level,
            seniority=SeniorityFact(
                0, hired or date(2025, 8, 1), SenioritySource.PAYSLIP
            ),
            contract_type=Permanent(),
            employment_period=None if hired is None else EmploymentPeriod(hired),
        ),
        employer=EmployerProfile(headcount=Headcount(1)),
        facts=PeriodFacts(events=events),  # type: ignore[arg-type]
    )
    return _ENGINE.calculate_period(
        request if opening is None else replace(request, opening_state=opening)
    )


def _base(result: PeriodResult) -> Decimal:
    (amount,) = (i.amount for i in result.pay_items if i.kind == "base_salary_earning")
    return amount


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


def test_twelve_months_from_the_hire_without_absence() -> None:
    """Hired 1 August 2025: July 2026 entry, August 2026 regular C4."""
    assert (_base(_run(7)), _base(_run(8))) == (_ENTRY, _C4)


def test_absence_of_the_run_moves_the_end_past_the_month() -> None:
    """Hired 25 August 2025, absent 3-12 August 2026: end 4 September."""
    hired = date(2025, 8, 25)
    absence = _absence(date(2026, 8, 3), date(2026, 8, 12), 8)
    assert _base(_run(8, hired)) == _C4
    assert _base(_run(8, hired, (absence,))) == _ENTRY


def test_a_run_on_the_entry_level_records_its_absences() -> None:
    """The February days and hours go into the closing state."""
    hours = AbsenceEvent(
        event_date=date(2026, 2, 20), hours=Decimal(2), hourly_rate=Decimal(8)
    )
    result = _run(2, events=(_absence(date(2026, 2, 2), date(2026, 2, 13), 10), hours))
    assert result.closing_state.accrual.entry_absence_days == _days(
        date(2026, 2, 2), 12
    )
    assert result.closing_state.accrual.entry_absence_hours == (
        (date(2026, 2, 20), Decimal(2)),
    )


def test_recorded_absences_move_a_later_run() -> None:
    """Unpaid 20 days in February and 20 in March: end 10 September 2026."""
    february = _run(2, events=(_absence(date(2026, 2, 2), date(2026, 2, 21), 14),))
    march = _run(
        3,
        events=(_absence(date(2026, 3, 2), date(2026, 3, 21), 14),),
        opening=february.closing_state,
    )
    april = _run(4, opening=march.closing_state)
    assert april.closing_state.accrual.entry_absence_days == (
        *_days(date(2026, 2, 2), 20),
        *_days(date(2026, 3, 2), 20),
    )
    assert _base(_run(8, opening=april.closing_state)) == _ENTRY
    assert _base(_run(9, opening=april.closing_state)) == _C4


def test_a_run_past_the_entry_level_records_nothing() -> None:
    """August pays C4: its absences are not recorded, the earlier kept."""
    opening = _run(7).closing_state
    absence = _absence(date(2026, 8, 17), date(2026, 8, 18), 2)
    result = _run(8, events=(absence,), opening=opening)
    assert result.closing_state.accrual.entry_absence_days == ()


def test_another_level_records_nothing() -> None:
    """Regular C4 counts no effective service."""
    absence = _absence(date(2026, 2, 2), date(2026, 2, 3), 2)
    result = _run(2, events=(absence,), level="C4")
    assert result.closing_state.accrual.entry_absence_days == ()


def test_imported_history_moves_the_end() -> None:
    """An import of 40 absent days: end 10 September; its sickness moves nothing."""
    opening = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            payments=paid_before(PayrollRun.regular(2026, 8)),
            sickness_episodes=(
                SicknessEpisode("a", date(2026, 2, 2), date(2026, 2, 21)),
            ),
            entry_absence_days=(
                *_days(date(2026, 4, 1), 20),
                *_days(date(2026, 3, 2), 20),
            ),
            inps_bases=(InpsBaseYtd(2026, other_employers=Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
        )
    )
    assert _base(_run(8, opening=opening)) == _ENTRY
    assert _base(_run(9, opening=opening)) == _C4


def test_hire_date_is_required() -> None:
    """Without the employment period the months cannot be counted."""
    with pytest.raises(InvalidInputError, match="months of effective service"):
        _run(7, hired=None)


def test_a_2026_hire_moves_to_c4_in_2027_across_the_tax_year() -> None:
    """Hired 1 March 2026, unpaid 20 days in May: C4 from March 2027.

    The competence year chains the absences of May into December; the
    closing of the tax year keeps them for January 2027, still entry.
    """
    hired = date(2026, 3, 1)
    year = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="portieri-fabbricati-confedilizia",
                level_code="C4_PRIMO_IMPIEGO",
                seniority=SeniorityFact(0, hired, SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            periods={
                5: PeriodFacts(
                    events=(_absence(date(2026, 5, 4), date(2026, 5, 23), 14),)
                )
            },
            payment_day=27,
        )
    )
    closing = year.period_results[-1].closing_state
    assert closing.accrual.entry_absence_days == _days(date(2026, 5, 4), 20)
    opening = _ENGINE.close_tax_year(closing)
    assert opening.accrual.entry_absence_days == _days(date(2026, 5, 4), 20)
    assert service_end(
        hired, 12, Absences(frozenset(opening.accrual.entry_absence_days))
    ) == date(2027, 3, 21)
    assert (
        past_service(
            hired,
            12,
            Absences(frozenset(opening.accrual.entry_absence_days)),
            date(2027, 2, 1),
        )
        is False
    )
    january = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 1),
            payment_date=date(2027, 1, 27),
            employment=Employment(
                ccnl_id="portieri-fabbricati-confedilizia",
                level_code="C4_PRIMO_IMPIEGO",
                seniority=SeniorityFact(0, hired, SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            opening_state=opening,
        )
    )
    assert _base(january) == Decimal("1316.33")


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


@pytest.mark.parametrize("partial", [False, True])
def test_absence_range_counts_the_start_but_not_the_end(*, partial: bool) -> None:
    """The hire day counts; a day on the unextended end does not."""
    first, last = date(2025, 8, 1), date(2026, 8, 1)
    absent = (
        Absences(hours=((first, Decimal(8)), (last, Decimal(8))))
        if partial
        else Absences(days=frozenset({first, last}))
    )
    assert absent.before(first, last) == 1


def test_absence_conversion_floors_before_any_division_rounding() -> None:
    """16 hours at 8.0001 per day are one whole day, not two."""
    start, end = date(2025, 8, 1), date(2026, 8, 1)
    absent = Absences(hours=((start, Decimal(16)),), daily_hours=Decimal("8.0001"))
    with localcontext(prec=4):
        assert absent.before(start, end) == 1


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


def test_hours_of_the_run_move_the_end() -> None:
    """Hired 25 August 2025, 80 hours absent in August 2026: end 4 September."""
    hours = tuple(
        AbsenceEvent(
            event_date=date(2026, 8, day), hours=Decimal(8), hourly_rate=Decimal(8)
        )
        for day in range(3, 13)
    )
    assert _base(_run(8, date(2025, 8, 25), hours)) == _ENTRY


def test_partial_absences_add_to_the_opening_hours_at_the_first_day_divisor() -> None:
    """2 imported + 3 + 4 run hours = 9; the 175.5 divisor gives 41/5 hours."""
    day = date(2026, 3, 10)
    request = _req(3, AbsenceEvent(day, Decimal(3)), AbsenceEvent(day, Decimal(4)))
    opening = request.opening_state
    request = replace(
        request,
        opening_state=replace(
            opening,
            accrual=replace(
                opening.accrual,
                entry_absence_hours=((day, Decimal(2)),),
            ),
        ),
        weekly_hours=None,
        full_time_weekly_hours=None,
        full_time_week_days=5,
    )
    ccnl = load_ccnl("portieri-fabbricati-confedilizia")
    entry = ccnl.level_by_code("C4_PRIMO_IMPIEGO")
    divisor = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 3, 1),
                valid_until=date(2026, 3, 2),
                value=Decimal("175.5"),
            ),
            ValidityPeriod(
                valid_from=date(2026, 3, 2), valid_until=None, value=Decimal(130)
            ),
        )
    )
    entry = entry.model_copy(update={"hourly_divisor": divisor})
    with localcontext(rounding=ROUND_HALF_EVEN):
        actual = known_absences(request, ccnl, entry)
    assert (actual.hours, actual.daily_hours) == (((day, Decimal(9)),), Decimal("8.2"))
    assert entry_absence_days(request, entry, entry) == ((), ((day, Decimal(9)),))


def test_extraordinary_leave_counts_both_ends_of_a_multiday_span() -> None:
    """From February 28 through March 2 is three days, in both months."""
    first, last = date(2026, 2, 28), date(2026, 3, 2)
    assert run_absences((ExtraordinaryLeaveEvent(first, last),)) == {
        first,
        date(2026, 3, 1),
        last,
    }


def test_sickness_does_not_move_the_end() -> None:
    """Hired 25 August 2025, sick 3-12 August 2026: C4 in August all the same.

    Maintainer decision of 2026-12-06: sickness is service (art. 2110 c. 3
    c.c.); an unpaid absence of the same days keeps the entry rate.
    """
    hired = date(2025, 8, 25)
    sick = SicknessEpisode("s", date(2026, 8, 3), date(2026, 8, 12))
    result = _run(8, hired, (sick,))
    assert _base(result) == _C4
    assert result.closing_state.accrual.entry_absence_days == ()
