"""Which runs settle the extra months and which days do not accrue them."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.facade import AbsenceEvent, OvertimeEvent
from italian_payroll_engine.events import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
)
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.qualification.services import (
    non_accruing_days,
    run_non_accruing_days,
    termination_settlements,
    worker_accrual_rule,
)
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

_YEAR = 2026


def test_employment_ending_in_a_later_year_settles_nothing() -> None:
    """An end in 2027 is not a termination of the 2026 payroll."""
    calendar = WorkCalendar.from_additional_months(_YEAR, 14)
    employment = EmploymentPeriod(date(2020, 1, 1), date(2027, 3, 31))
    assert termination_settlements(calendar, employment, frozenset()) == {}
    assert termination_settlements(calendar, None, frozenset()) == {}


def test_only_flagged_absence_days_are_collected() -> None:
    """Flagged absences count whatever run they belong to; others do not."""
    flagged = AbsenceEvent(
        event_date=date(_YEAR, 4, 1),
        hours=Decimal(8),
        hourly_rate=Decimal(10),
        suspends_accrual=True,
    )
    unflagged = AbsenceEvent(
        event_date=date(_YEAR, 5, 1), hours=Decimal(8), hourly_rate=Decimal(10)
    )
    overtime = OvertimeEvent(
        event_date=date(_YEAR, 5, 2), hours=Decimal(1), hourly_rate=Decimal(10)
    )
    days = non_accruing_days((unflagged, overtime, flagged))
    assert days == frozenset({date(_YEAR, 4, 1)})


def test_contractual_unpaid_parental_leave_suspends_two_days() -> None:
    """The domestic unpaid-parental clause removes March 9 and 10 rateo days."""
    leave = ParentalLeaveEvent(
        date(_YEAR, 3, 9),
        date(_YEAR, 3, 10),
        date(2025, 12, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    assert non_accruing_days(
        (leave,), load_ccnl("lavoro-domestico-convivente")
    ) == frozenset({date(_YEAR, 3, 9), date(_YEAR, 3, 10)})


def test_probation_end_settles_only_the_thirteenth() -> None:
    """Edilizia ANCE art. 64: probation excludes the fourteenth.

    Hired January 1 and leaving March 31 gives three thirteenth ratei:
    January, February and March, hence 3/12 of one month's salary.
    """
    calendar = WorkCalendar.from_additional_months(_YEAR, 14)
    period = EmploymentPeriod(
        date(_YEAR, 1, 1),
        date(_YEAR, 3, 31),
        probation_until=date(_YEAR, 3, 31),
    )
    rule = worker_accrual_rule(load_ccnl("edilizia-ance-impiegati"), "3", None)
    result = termination_settlements(calendar, period, frozenset(), rule)
    (thirteenth,) = result[PayrollRun.regular(_YEAR, 3).run_id]
    assert thirteenth == ExtraMonthAccrual(
        kind=ExtraMonthKind.THIRTEENTH,
        window=AccrualWindow(date(_YEAR, 1, 1), date(_YEAR, 1, 1), date(_YEAR, 12, 31)),
        months=3,
        ended_on=date(_YEAR, 3, 31),
        rule=rule,
    )
    assert thirteenth.kind is ExtraMonthKind.THIRTEENTH
    assert thirteenth.months == 3
    assert thirteenth.fraction == Decimal(3) / 12


def test_payment_on_last_day_does_not_settle_the_old_window_again() -> None:
    """A June payment on the last employed day pays the old June window.

    Leaving July 31 with a June fourteenth paid on July 31 settles only
    July's single rateo for next year's June, not the already-paid 12 ratei.
    """
    calendar = WorkCalendar.from_additional_months(_YEAR, 14)
    period = EmploymentPeriod(date(2025, 7, 1), date(_YEAR, 7, 31))
    result = termination_settlements(
        calendar,
        period,
        frozenset(),
        payment_dates={"fourteenth": date(_YEAR, 7, 31)},
    )
    (thirteenth, next_fourteenth) = result[PayrollRun.regular(_YEAR, 7).run_id]
    assert next_fourteenth == ExtraMonthAccrual(
        kind=ExtraMonthKind.FOURTEENTH,
        window=AccrualWindow(
            date(_YEAR, 7, 1), date(_YEAR, 7, 1), date(_YEAR + 1, 6, 30)
        ),
        months=1,
        ended_on=date(_YEAR, 7, 31),
    )
    assert thirteenth == ExtraMonthAccrual(
        kind=ExtraMonthKind.THIRTEENTH,
        window=AccrualWindow(date(_YEAR, 1, 1), date(_YEAR, 1, 1), date(_YEAR, 12, 31)),
        months=7,
        ended_on=date(_YEAR, 7, 31),
    )
    assert thirteenth.fraction == Decimal(7) / 12
    assert termination_settlements(calendar, period, frozenset()) == result


def test_run_deducts_a_whole_unpaid_day_under_the_hotel_clause() -> None:
    """Turismo Federalberghi art. 160 c. 3: April 8 absent eight hours.

    The full eight-hour day suspends one day of the April rateo; an
    unflagged absence still takes that day off under the contractual clause.
    """
    ccnl = load_ccnl("turismo-federalberghi")
    day = date(_YEAR, 4, 8)
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=_YEAR, month=4),
        payment_date=date(_YEAR, 4, 30),
        ccnl_id="turismo-federalberghi",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(50)),
        events=(AbsenceEvent(day, Decimal(8), hourly_rate=Decimal(5)),),
    )
    assert run_non_accruing_days(request, ccnl) == frozenset({day})


def test_run_includes_the_sickness_recorded_before_it() -> None:
    """Domestic art. 39 c. 3: ten sick days accrue, days 11 and 12 do not.

    The ten-day episode from January 1 to 10 is in the opening state;
    January 11 and 12 are past the initial six-month comporto.
    """
    ccnl = load_ccnl("lavoro-domestico-convivente")
    zero = PeriodState.zero()
    episode = SicknessEpisode("s", date(_YEAR, 1, 1), date(_YEAR, 1, 12))
    opening = replace(zero, accrual=replace(zero.accrual, sickness_episodes=(episode,)))
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=_YEAR, month=1),
        payment_date=date(_YEAR, 1, 31),
        ccnl_id="lavoro-domestico-convivente",
        level_code="BS",
        employer=EmployerProfile(headcount=Headcount(1)),
        employment_period=EmploymentPeriod(date(_YEAR, 1, 1)),
        seniority=SeniorityFact(0, date(_YEAR, 1, 1), SenioritySource.PAYSLIP),
        opening_state=opening,
    )
    assert run_non_accruing_days(request, ccnl) == frozenset({
        date(_YEAR, 1, 11),
        date(_YEAR, 1, 12),
    })


def test_national_holidays_do_not_exhaust_working_day_comporto() -> None:
    """Unionchimica art. 45: the first 215 working sick days accrue ratei.

    January 1 to November 4 is 308 days, exactly 44 five-day weeks:
    220 weekdays less five weekday national holidays (Jan 1 and 6,
    Apr 6, May 1, Jun 2) gives 215; November 5 is day 216.
    """
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica")
    zero = PeriodState.zero()
    episode = SicknessEpisode("s", date(_YEAR, 1, 1), date(_YEAR, 11, 5))
    opening = replace(zero, accrual=replace(zero.accrual, sickness_episodes=(episode,)))
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=_YEAR, month=11),
        payment_date=date(_YEAR, 11, 30),
        ccnl_id="chimica-affini-pmi-unionchimica",
        level_code=ccnl.levels[0].code,
        employer=EmployerProfile(headcount=Headcount(50)),
        employment_period=EmploymentPeriod(date(_YEAR, 1, 1)),
        seniority=SeniorityFact(0, date(_YEAR, 1, 1), SenioritySource.PAYSLIP),
        opening_state=opening,
    )
    assert run_non_accruing_days(request, ccnl) == frozenset({date(_YEAR, 11, 5)})
