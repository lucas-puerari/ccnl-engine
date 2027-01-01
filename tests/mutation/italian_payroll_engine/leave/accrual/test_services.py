"""The facts a real run of March 2026 hands to the leave accrual.

Each test runs a Commercio worker (level 4, hired on 1 January 2020 unless
stated) and reads the :class:`AccrualFacts` the run built, so the expected
values follow the calendar and the stated inputs.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.leave import services as leave_services
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.services import accrual_facts
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    import pytest

_D = Decimal
_HIRED = date(2020, 1, 1)


def _month(service: MonthService | None) -> MonthService:
    """Return the month service the run built, which the test needs.

    Returns:
        The month service.
    """
    assert service is not None
    return service


def _facts(
    monkeypatch: pytest.MonkeyPatch, *events: object, **worker: object
) -> AccrualFacts:
    """Return the facts the accrual of the run of March 2026 reads.

    Returns:
        The facts the leave step of the run built.
    """
    seen: list[AccrualFacts] = []

    def record(ctx: object, rules: object) -> AccrualFacts:
        facts = accrual_facts(ctx, rules)  # type: ignore[arg-type]
        seen.append(facts)
        return facts

    monkeypatch.setattr(leave_services, "accrual_facts", record)
    commercio_run(*events, **worker)  # type: ignore[arg-type]
    return seen[-1]


def test_a_full_time_worker_serves_every_day_of_march(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """March 2026 has 31 days, 5 Sundays and 22 weekdays; all are served.

    Hired in 2020, the worker has 74 completed months on 1 March 2026 (6 years
    and 2 months). The only abolished festivity of March is 19 March (Thursday).
    """
    facts = _facts(monkeypatch)

    assert facts.quadro is False
    assert facts.fixed_term is False
    assert facts.hired_on == _HIRED
    assert facts.headcount == 20
    assert facts.seniority_months == 74
    assert facts.operaio_months is None
    assert facts.week_days == 5
    assert facts.part_time_ratio == _D(1)
    assert facts.vertical_week_ratio is None
    assert facts.qualifying_shifts is None
    assert facts.weekly_shifts is None
    assert facts.festivities == 1
    assert facts.scheduled_festivities == 1
    assert facts.worked_weeks == 5
    assert facts.service == MonthService(
        31, 31, known=True, working=26, weekdays=22, month_weekdays=22
    )
    assert facts.employment == facts.service
    assert facts.paid == facts.service
    assert facts.paid_no_parental == facts.service
    assert facts.worked == facts.service
    assert facts.ferie_service is None
    assert facts.permit_service is None


def test_a_quadro_is_flagged_by_the_category(monkeypatch: pytest.MonkeyPatch) -> None:
    """Only the worker whose category is quadro has the flag."""
    facts = _facts(monkeypatch, category=WorkerCategory.QUADRO)

    assert facts.quadro is True


def test_a_fixed_term_contract_is_flagged(monkeypatch: pytest.MonkeyPatch) -> None:
    """A fixed-term contract sets the flag; a permanent one does not."""
    facts = _facts(monkeypatch, contract_type=FixedTerm())

    assert facts.fixed_term is True


def test_the_operaio_months_are_those_of_the_recognised_seniority(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A stated seniority gives its operaio months; an unknown one gives none."""
    seniority = replace(
        SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS), operaio_months=12
    )

    facts = _facts(monkeypatch, seniority=seniority)
    unknown = _facts(monkeypatch, seniority=None)

    assert facts.operaio_months == 12
    assert facts.seniority_months == 74
    assert unknown.operaio_months is None
    assert unknown.seniority_months is None


def test_the_rotation_facts_are_copied_from_the_worker(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A qualifying rotation of 18 weekly shifts is passed on as stated."""
    facts = _facts(monkeypatch, qualifying_shifts=True, weekly_shifts=18)

    assert facts.qualifying_shifts is True
    assert facts.weekly_shifts == 18


def test_a_worker_hired_on_the_20th_serves_from_that_day(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Hired Friday 20 March 2026: 12 days served (20 to 31), 2 Sundays in them.

    Working days are 10 (12 minus the Sundays 22 and 29); weekdays are 8
    (Friday 20, 23 to 27, 30 and 31). The festivity of 19 March comes before the
    hire, so no festivity is served. The weeks ending 22 and 29 March have
    worked days: 2 weeks.
    """
    period = EmploymentPeriod(date(2026, 3, 20))

    facts = _facts(
        monkeypatch,
        employment_period=period,
        seniority=SeniorityFact.since(
            date(2026, 3, 20), SenioritySource.EMPLOYER_RECORDS
        ),
    )

    expected = MonthService(
        12, 31, known=True, working=10, weekdays=8, month_weekdays=22
    )
    assert facts.service == expected
    assert facts.employment == expected
    assert facts.paid == expected
    assert facts.paid_no_parental == expected
    assert facts.worked == expected
    assert facts.festivities == 0
    assert facts.scheduled_festivities == 0
    assert facts.worked_weeks == 2
    assert facts.hired_on == date(2026, 3, 20)
    assert facts.seniority_months == 0


def test_a_saturday_hire_has_no_worked_week_of_its_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Hired Saturday 21 March: Saturday and Sunday 22 are not worked days.

    The week ending 22 March therefore has no worked day; the week ending 29
    March (Monday to Friday worked) is the only one. A Saturday is not a
    worked day of the full-time week of five days.
    """
    facts = _facts(
        monkeypatch,
        employment_period=EmploymentPeriod(date(2026, 3, 21)),
        seniority=SeniorityFact.since(
            date(2026, 3, 21), SenioritySource.EMPLOYER_RECORDS
        ),
    )

    assert facts.worked_weeks == 1
    assert facts.service.served == 11


def test_the_part_time_ratio_is_the_weekly_hours_over_the_full_week(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """20 weekly hours against a full-time week of 40 give one half."""
    facts = _facts(
        monkeypatch,
        weekly_hours=WeeklyHours(_D(20)),
        full_time_weekly_hours=WeeklyHours(_D(40)),
    )

    assert facts.part_time_ratio == _D("0.5")


def test_the_vertical_ratio_is_the_worked_days_over_the_full_week(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two days of 8 hours (Monday, Tuesday) out of five: ratio 2/5.

    A 1-hour day is worked too, so three days of (8, 8, 1) give 3/5.
    Five worked days give no ratio: the worker is full time.
    """
    two_days = WorkPattern(weekday_hours=(_D(8), _D(8), *(_D(0),) * 5))
    one_hour = WorkPattern(weekday_hours=(_D(8), _D(8), _D(1), *(_D(0),) * 4))
    full = WorkPattern(weekday_hours=(_D(8),) * 5 + (_D(0), _D(0)))

    two = _facts(monkeypatch, work_pattern=two_days)
    three = _facts(monkeypatch, work_pattern=one_hour)
    five = _facts(monkeypatch, work_pattern=full)

    assert two.vertical_week_ratio == _D(2) / _D(5)
    assert three.vertical_week_ratio == _D(3) / _D(5)
    assert five.vertical_week_ratio is None


def test_a_vertical_worker_works_only_the_months_of_the_pattern(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A pattern with months that exclude March leaves every day of March idle.

    An idle month is not served, so no day of it is served, in the accrual and
    in the employment alike.
    """
    pattern = WorkPattern(
        weekday_hours=(_D(8),) * 5 + (_D(0), _D(0)),
        months=frozenset({4, 5, 6, 7, 8, 9, 10, 11, 12}),
    )

    facts = _facts(monkeypatch, work_pattern=pattern)

    assert facts.service.served == 0
    assert _month(facts.employment).served == 0
    assert facts.scheduled_festivities == 0


def test_unpaid_leave_stops_the_festivity_and_the_weeks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Unpaid leave from 16 to 22 March covers the festivity of 19 March.

    Seven days are suspended: 24 days are served; no festivity is served and
    the week ending 22 March, wholly suspended, is not a worked week.
    """
    leave = AbsenceEvent(
        date(2026, 3, 16),
        _D(56),
        end_date=date(2026, 3, 22),
        working_days=5,
        no_pay_due=True,
        suspends_accrual=True,
        reason="unpaid_family_leave",
    )

    facts = _facts(monkeypatch, leave)

    assert _month(facts.paid).served == 24
    assert facts.festivities == 0
    assert facts.scheduled_festivities == 0
    assert facts.worked_weeks == 4


def test_parental_and_sick_days_leave_the_worked_days(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Parental leave 2 to 8 March, sickness 9 to 11 March.

    Parental days stay in the paid days (31) but leave the paid days without
    parental leave (24). Worked days also lose the sick days: 31 - 7 - 3 = 21.
    """
    parental = ParentalLeaveEvent(
        date(2026, 3, 2),
        date(2026, 3, 8),
        date(2024, 5, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    sick = SicknessEpisode("ill", date(2026, 3, 9), date(2026, 3, 11))

    facts = _facts(monkeypatch, parental, sick)

    assert _month(facts.paid).served == 31
    assert _month(facts.paid_no_parental).served == 24
    assert _month(facts.worked).served == 21
    assert _month(facts.worked).known is True


def test_an_injury_past_day_180_stops_the_paid_days_of_march(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Injury from 10 September 2025: day 180 is 9 March 2026.

    Commercio art. 193 ends the accrual from that day: 23 days (9 to 31 March)
    are late, so 8 days (1 to 8 March, 2 of them Sundays) are served.
    """
    injury = WorkInjuryEvent(date(2025, 9, 10), date(2026, 3, 31))

    facts = _facts(monkeypatch, injury)

    assert _month(facts.paid).served == 8
    assert _month(facts.paid).working == 6
    assert _month(facts.worked).served == 8
    assert facts.service.served == 31


def test_a_festivity_of_a_day_not_worked_is_not_scheduled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Thursday is a rest day of the pattern: 19 March is served but not scheduled.

    The festivity counts in the served festivities (it is a day of the employment
    and not suspended) but not in the scheduled ones, which need a worked day.
    """
    pattern = WorkPattern(
        weekday_hours=(_D(8), _D(8), _D(8), _D(0), _D(8), _D(0), _D(0))
    )

    facts = _facts(monkeypatch, work_pattern=pattern)

    assert facts.festivities == 1
    assert facts.scheduled_festivities == 0


def test_a_part_day_suspension_on_a_festivity_stops_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two hours of unpaid leave on 19 March: a quarter of the day, not a whole one.

    The day still suspends the accrual (no festivity served, 30 days served), but
    it is not a whole absence, so the scheduled festivities must drop it too.
    """
    leave = AbsenceEvent(
        date(2026, 3, 19),
        _D(2),
        end_date=date(2026, 3, 19),
        working_days=1,
        no_pay_due=True,
        suspends_accrual=True,
        reason="unpaid_family_leave",
    )

    facts = _facts(monkeypatch, leave)

    assert _month(facts.paid).served == 30
    assert facts.festivities == 0
    assert facts.scheduled_festivities == 0


def test_a_pattern_of_the_week_decides_the_worked_weeks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Hired Wednesday 18 March, working Monday and Tuesday only.

    The week ending 22 March has no Monday or Tuesday of the worker (16 and 17
    March come before the hire), so it is not worked; the week ending 29 March
    (23 and 24 March worked) is: one worked week. Under the full-time week of
    Monday to Friday the week ending 22 March would count too.
    """
    pattern = WorkPattern(weekday_hours=(_D(8), _D(8), *(_D(0),) * 5))

    facts = _facts(
        monkeypatch,
        employment_period=EmploymentPeriod(date(2026, 3, 18)),
        seniority=SeniorityFact.since(
            date(2026, 3, 18), SenioritySource.EMPLOYER_RECORDS
        ),
        work_pattern=pattern,
    )

    assert facts.worked_weeks == 1
