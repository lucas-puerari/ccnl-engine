"""Facts passed to the leave accrual rules, without running a payslip."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Unpack, cast

import pytest
from typing_extensions import TypedDict

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.leave.accrual.patron.rules import PatronDay
from italian_payroll_engine.leave.accrual.services import (
    _idle_days,
    _scheduled_hours,
    _week_hours,
    accrual_facts,
    vertical_week_ratio,
)
from italian_payroll_engine.leave.hours.models import PeriodHours
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.leave.accrual.models import AccrualFacts
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_RULES = LeaveRules(default_annual_days=_D(26))
_EMPLOYER = EmployerProfile(headcount=Headcount(20))
_FEB = date(2026, 2, 1)
_FEB_HIRE = EmploymentPeriod(date(2026, 2, 2))
_PAST_HIRE = EmploymentPeriod(date(2025, 1, 1))
_MONDAY = WorkPattern(weekday_hours=(_D(1), *(_D(0),) * 6))


class _RequestFacts(TypedDict, total=False):
    employment_period: EmploymentPeriod
    category: WorkerCategory
    events: tuple[WorkEvent, ...]
    contract_type: Permanent | FixedTerm | Apprentice
    weekly_hours: WeeklyHours
    full_time_weekly_hours: WeeklyHours
    full_time_week_days: int | None
    work_pattern: WorkPattern | None
    month_segments: tuple[MonthSegment, ...]
    qualifying_shifts: bool
    weekly_shifts: int
    roles: frozenset[str]
    rota: Rota
    seniority: SeniorityFact


def _request(
    month: date = _FEB,
    ccnl: str = "commercio-confcommercio",
    level: str = "4",
    employer: EmployerProfile = _EMPLOYER,
    **facts: Unpack[_RequestFacts],
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=employer,
        period_id=PeriodId(month.year, month.month),
        payment_date=month.replace(day=27),
        ccnl_id=ccnl,
        level_code=level,
        **facts,
    )


def _context(request: PeriodCalculationRequest) -> RunContext:
    return build_context(request, bundled_repository(), bundled_policies())


def _weekly_rules() -> LeaveRules:
    """Return the leave rules of the ABI, which credit the weeks worked.

    Returns:
        The rules with a weekly permit.
    """
    return present(present(load_ccnl("bancari-abi").work_rules).leave_rules)


def _facts(
    request: PeriodCalculationRequest, rules: LeaveRules = _RULES
) -> AccrualFacts:
    return accrual_facts(_context(request), rules)


def _parental(start: date, end: date) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(start, end, date(2025, 1, 1), ParentalLeaveTaken(0, 0, 0))


def _sick(start: date, end: date) -> SicknessEpisode:
    return SicknessEpisode(
        "illness",
        start,
        end,
        hospital_stays=(),
        serious_illness=False,
        excluded_comporto_days=(),
    )


@pytest.mark.parametrize(
    ("pattern", "expected"),
    [
        (None, frozenset()),
        (WorkPattern(months=frozenset({2})), frozenset()),
        (
            WorkPattern(months=frozenset({3})),
            frozenset(date(2028, 2, d) for d in range(1, 30)),
        ),
    ],
    ids=["unstated", "active", "idle-leap-month"],
)
def test_idle_days_include_both_ends_of_an_inactive_month(
    pattern: WorkPattern | None, expected: frozenset[date]
) -> None:
    """An inactive February in a leap year has 29 idle days, not 28."""
    assert _idle_days(_request(date(2028, 2, 1), work_pattern=pattern)) == expected


@pytest.mark.parametrize(
    ("pattern", "full_days", "hours", "ratio"),
    [
        (None, None, (1, 1, 1, 1, 1, 0, 0), None),
        (WorkPattern(months=frozenset({2})), 6, (1, 1, 1, 1, 1, 1, 0), None),
        (_MONDAY, None, (1, 0, 0, 0, 0, 0, 0), _D("0.2")),
        (
            WorkPattern(weekday_hours=(_D(2),) * 5 + (_D(0),) * 2),
            5,
            (2, 2, 2, 2, 2, 0, 0),
            None,
        ),
    ],
    ids=["default", "months-only", "vertical", "horizontal"],
)
def test_week_pattern_distinguishes_hours_from_days_worked(
    pattern: WorkPattern | None,
    full_days: int | None,
    hours: tuple[int, ...],
    ratio: Decimal | None,
) -> None:
    """Monday alone is one of five days; short hours on all five are not vertical."""
    request = _request(work_pattern=pattern, full_time_week_days=full_days)
    assert _week_hours(request) == tuple(map(_D, hours))
    assert vertical_week_ratio(request, _RULES) == ratio


@pytest.mark.parametrize(
    ("leave_week", "weekly", "full_time", "expected"),
    [
        (5, 37, 37, None),
        (5, 36, 37, _D("0.8")),
        (None, 37, 37, _D("0.8")),
        (5, None, 37, _D("0.8")),
        (5, 37, None, _D("0.8")),
    ],
)
def test_only_part_time_prorates_a_fixed_leave_week(
    leave_week: int | None,
    weekly: int | None,
    full_time: int | None,
    expected: Decimal | None,
) -> None:
    """Four long days of a full-time week of five are not a vertical part time."""
    daily = _D(weekly or 32) / 4
    facts: _RequestFacts = {
        "full_time_week_days": 5,
        "work_pattern": WorkPattern(weekday_hours=(*(daily,) * 4, *(_D(0),) * 3)),
    }
    if weekly is not None:
        facts["weekly_hours"] = WeeklyHours(_D(weekly))
    if full_time is not None:
        facts["full_time_weekly_hours"] = WeeklyHours(_D(full_time))
    request = _request(**facts)
    rules = LeaveRules(default_annual_days=_D(20), ferie_week_days=leave_week)
    assert vertical_week_ratio(request, rules) == expected


@pytest.mark.parametrize(
    ("stated", "pattern", "day"),
    [
        (None, None, "7.4"),
        (20, None, "4"),
        (20, 6, "6"),
    ],
)
def test_day_length_for_detecting_whole_day_leave(
    stated: int | None,
    pattern: int | None,
    day: str,
) -> None:
    """The daily pattern wins, then stated weekly hours, then the ABI common day."""
    ccnl = load_ccnl("bancari-abi")
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                weekly_hours=None if stated is None else WeeklyHours(Decimal(stated)),
                full_time_weekly_hours=None,
                full_time_week_days=5,
                work_pattern=None
                if pattern is None
                else WorkPattern(
                    weekday_hours=(Decimal(pattern),) * 5 + (Decimal(0),) * 2
                ),
            ),
            contract=SimpleNamespace(
                ccnl=ccnl,
                level=ccnl.level_by_code("3A1"),
                tctx=SimpleNamespace(competence=date(2026, 4, 1)),
            ),
        ),
    )
    assert _scheduled_hours(ctx) == (Decimal(day),) * 5 + (Decimal(0),) * 2


def test_idle_month_does_not_count_as_employment_for_accrual() -> None:
    """All February dates are idle, even though the employment has not ended."""
    facts = _facts(
        _request(
            employment_period=_FEB_HIRE,
            work_pattern=WorkPattern(months=frozenset({3})),
        )
    )
    assert present(facts.employment).served == facts.service.served == 0


@pytest.mark.parametrize(
    ("suspends", "served", "known"),
    [(True, 26, True), (False, 27, True), (None, 27, False)],
)
def test_suspension_changes_service_but_not_employment(
    suspends: bool | None, served: int, *, known: bool
) -> None:
    """Only a stated suspension reduces the 27 days of service after hire."""
    facts = _facts(
        _request(
            employment_period=_FEB_HIRE,
            events=(AbsenceEvent(date(2026, 2, 2), _D(1), suspends_accrual=suspends),),
        )
    )
    employment = present(facts.employment)
    assert employment.served == 27
    assert employment.known is True
    assert facts.service.served == served
    assert facts.service.known is known
    assert facts.hired_on == date(2026, 2, 2)


@pytest.mark.parametrize(
    ("field", "served"), [("paid", 26), ("paid_no_parental", 24), ("worked", 23)]
)
def test_each_service_basis_excludes_its_own_days(field: str, served: int) -> None:
    """27 employed days, less one unpaid, two parental and one sick day in turn."""
    facts = _facts(
        _request(
            employment_period=_FEB_HIRE,
            full_time_week_days=5,
            weekly_hours=WeeklyHours(_D(40)),
            full_time_weekly_hours=WeeklyHours(_D(40)),
            events=(
                AbsenceEvent(
                    date(2026, 2, 2), _D(8), working_days=1, suspends_accrual=False
                ),
                _parental(date(2026, 2, 3), date(2026, 2, 4)),
                _sick(date(2026, 2, 5), date(2026, 2, 5)),
            ),
        )
    )
    service = getattr(facts, field)
    assert service.served == served
    assert service.known is True


def test_parental_share_adds_parental_days_to_other_unpaid_days() -> None:
    """February has 20 weekdays: one suspended day, plus two parental days."""
    facts = _facts(
        _request(
            events=(
                AbsenceEvent(date(2026, 2, 2), _D(1), suspends_accrual=True),
                _parental(date(2026, 2, 3), date(2026, 2, 4)),
            )
        )
    )
    assert facts.unpaid_share == _D(1) / 20
    assert facts.parental_share == _D(3) / 20


def test_domestic_parental_leave_suspends_accrual() -> None:
    """Domestic work art. 25 c. 7: two days of parental leave do not accrue ferie."""
    facts = _facts(
        _request(
            ccnl="lavoro-domestico-non-convivente",
            level="BS",
            weekly_hours=WeeklyHours(_D(20)),
            events=(_parental(date(2026, 2, 3), date(2026, 2, 4)),),
        )
    )
    assert facts.service.served == 28 - 2


def test_days_past_the_seniority_band_for_injury_are_not_paid_service() -> None:
    """Domestic work art. 29: below six months, day 11 no longer counts."""
    start = date(2026, 2, 2)
    facts = _facts(
        _request(
            ccnl="lavoro-domestico-non-convivente",
            level="BS",
            weekly_hours=WeeklyHours(_D(20)),
            employment_period=_FEB_HIRE,
            seniority=SeniorityFact(1, _FEB, SenioritySource.EMPLOYER_RECORDS),
            events=(WorkInjuryEvent(start, date(2026, 2, 12)),),
        )
    )
    assert present(facts.paid).served == 27 - 1


def test_a_week_needs_a_scheduled_day_worked_during_employment() -> None:
    """The Sundays of Feb 1 and 8 do not count: before hire and Monday absent."""
    facts = _facts(
        _request(
            employment_period=_FEB_HIRE,
            work_pattern=_MONDAY,
            events=(AbsenceEvent(date(2026, 2, 2), _D(1), suspends_accrual=True),),
        ),
        _weekly_rules(),
    )
    assert facts.worked_weeks == 2  # Feb 15 and 22 only.
    assert facts.vertical_week_ratio == _D("0.2")


@pytest.mark.parametrize(("clause", "ratio"), [(None, "0.5"), (PeriodHours(), "0.75")])
def test_period_hours_use_the_mean_instead_of_the_current_week(
    clause: PeriodHours | None, ratio: str
) -> None:
    """Fourteen days at 40/40 and fourteen at 20/40 give a 3/4 month."""
    full, half = WeeklyHours(_D(40)), WeeklyHours(_D(20))
    facts = _facts(
        _request(
            weekly_hours=half,
            full_time_weekly_hours=full,
            month_segments=(
                MonthSegment(_FEB, "4", full),
                MonthSegment(date(2026, 2, 15), "4", half),
            ),
        ),
        LeaveRules(default_annual_days=_D(26), period_hours=clause),
    )
    assert facts.part_time_ratio == _D(ratio)
    assert facts.hours_ratio == _D("0.75")
    assert facts.full_time_week == _D(40)


@pytest.mark.parametrize(
    ("first", "events", "pattern", "week", "served", "scheduled"),
    [
        (1, (), None, 5, 1, 1),
        (20, (), None, 5, 0, 0),
        (1, (), _MONDAY, 5, 1, 0),
        (
            1,
            (
                AbsenceEvent(
                    date(2027, 3, 19), _D(8), working_days=1, suspends_accrual=False
                ),
            ),
            None,
            5,
            0,
            0,
        ),
        (
            1,
            (AbsenceEvent(date(2027, 3, 19), _D(1), suspends_accrual=True),),
            WorkPattern(weekday_hours=(_D(0),) * 4 + (_D(8), _D(0), _D(0))),
            4,
            0,
            0,
        ),
    ],
    ids=["worked", "before-hire", "outside-pattern", "unpaid", "suspended-friday"],
)
def test_abolished_festivities_count_only_when_served(
    first: int,
    events: tuple[WorkEvent, ...],
    pattern: WorkPattern | None,
    week: int,
    served: int,
    scheduled: int,
) -> None:
    """A suspension on Friday March 19 blocks credit even outside the full-time week."""
    facts = _facts(
        _request(
            date(2027, 3, 1),
            employment_period=EmploymentPeriod(date(2027, 3, first)),
            work_pattern=pattern,
            full_time_week_days=week,
            events=events,
        )
    )
    assert facts.festivities == served
    assert facts.scheduled_festivities == scheduled


@pytest.mark.parametrize(
    ("ccnl", "level", "week", "expected"),
    [
        ("commercio-confcommercio", "4", None, 5),
        ("commercio-confcommercio", "4", 6, 6),
        ("chimica-affini-pmi-unionchimica", "D", 6, 5),
    ],
    ids=["default", "six-day-week", "ferie-in-fifths"],
)
def test_ferie_week_uses_fifths_only_under_that_clause(
    ccnl: str, level: str, week: int | None, expected: int
) -> None:
    """The fifths clause overrides even a stated six-day working week."""
    facts = _facts(_request(ccnl=ccnl, level=level, full_time_week_days=week))
    assert facts.week_days == expected
    assert facts.ferie_service is None  # No sickness cut has applied.
    assert facts.permit_service is None


@pytest.mark.parametrize("field", ["ferie_service", "permit_service", "worked_weeks"])
def test_days_past_comporto_stop_additional_accrual(field: str) -> None:
    """Unionchimica: a year exceeds 215 working days; June 1 to 7 are past the cap."""
    june = date(2026, 6, 1)
    facts = _facts(
        _request(
            june,
            ccnl="chimica-affini-pmi-unionchimica",
            level="D",
            employment_period=_PAST_HIRE,
            category=WorkerCategory.IMPIEGATO,
            seniority=SeniorityFact(24, june, SenioritySource.EMPLOYER_RECORDS),
            events=(_sick(date(2025, 2, 3), date(2026, 6, 7)),),
        ),
        _weekly_rules() if field == "worked_weeks" else _RULES,
    )
    if field == "worked_weeks":
        assert facts.worked_weeks == 3  # Sundays June 14, 21 and 28.
    else:
        service = getattr(facts, field)
        assert service.served == 30 - 7
        assert service.known is True


def test_the_seventh_whole_sick_month_removes_one_twelfth() -> None:
    """ABI's six-month protection does not cover July after six sick months."""
    ctx = _context(
        _request(
            date(2026, 7, 1),
            "bancari-abi",
            "3A4",
            employment_period=_PAST_HIRE,
            events=(_sick(date(2026, 1, 1), date(2026, 7, 31)),),
        )
    )
    rules = present(present(ctx.contract.ccnl.work_rules).leave_rules)
    assert accrual_facts(ctx, rules).sick_twelfths == _D(-1)


def test_recognised_seniority_keeps_the_months_served_as_operaio() -> None:
    """January's 36 recognised months age to 37; the former category stays at 24."""
    facts = _facts(
        _request(
            seniority=SeniorityFact(
                36,
                date(2026, 1, 1),
                SenioritySource.EMPLOYER_RECORDS,
                operaio_months=24,
            )
        )
    )
    assert facts.seniority_months == 37
    assert facts.operaio_months == 24


def test_resolved_quadro_level_sets_the_quadro_fact() -> None:
    """Commercio level Q identifies a quadro without an explicit request category."""
    assert _facts(_request(level="Q")).quadro is True


def test_rota_role_is_added_to_the_workers_stated_roles() -> None:
    """A 5+1 rota identifies a guard without replacing other roles."""
    facts = _facts(_request(roles=frozenset({"disabled_law_68"}), rota=Rota.FIVE_ONE))
    assert facts.roles == frozenset({"disabled_law_68", "rota_5_1"})


def test_subsector_and_night_rotation_are_available_to_accrual() -> None:
    """The sector and the qualifying rotation remain distinct facts."""
    facts = _facts(
        _request(
            employer=EmployerProfile(
                headcount=Headcount(20), subsector="agenzie_scommesse"
            ),
            qualifying_shifts=True,
            weekly_shifts=15,
        )
    )
    assert facts.subsector == "agenzie_scommesse"
    assert facts.qualifying_shifts is True
    assert facts.weekly_shifts == 15


@pytest.mark.parametrize(
    ("contract", "fixed", "seasonal", "half", "over", "first_level"),
    [
        (Permanent(), False, False, None, False, False),
        (FixedTerm(peak_period=True), True, True, None, False, False),
        (Apprentice(20, track="livelli_2_5"), False, False, True, False, False),
        (
            Apprentice(39, track="livelli_2_5", training_ends_on=date(2026, 1, 31)),
            False,
            False,
            None,
            True,
            False,
        ),
        (
            Apprentice(
                8,
                programme=ApprenticeshipProgramme.FIRST_LEVEL,
                hours=DualHours(_D(0), _D(0), _D(100)),
            ),
            False,
            False,
            None,
            False,
            True,
        ),
    ],
    ids=["permanent", "peak-term", "second-half", "completed", "first-level"],
)
def test_accrual_facts_distinguish_the_employment_contract(
    contract: Permanent | FixedTerm | Apprentice,
    *,
    fixed: bool,
    seasonal: bool,
    half: bool | None,
    over: bool,
    first_level: bool,
) -> None:
    """Only a current professionalising apprentice has a half of the training."""
    facts = _facts(_request(contract_type=contract))
    assert facts.fixed_term is fixed
    assert facts.seasonal_term is seasonal
    assert facts.entry_pay is False
    assert facts.apprentice_half is half
    assert facts.apprenticeship_over is over
    assert facts.first_level is first_level


def test_the_entry_pay_fact_is_carried_from_permanent_employment() -> None:
    """A newly hired ABI complementary worker is on entry pay."""
    facts = _facts(
        _request(
            ccnl="bancari-abi",
            level="3A1",
            contract_type=Permanent(entry_pay=True),
            employment_period=_FEB_HIRE,
            roles=frozenset({"complementary_activity"}),
            seniority=SeniorityFact.since(
                _FEB_HIRE.started_on, SenioritySource.EMPLOYER_RECORDS
            ),
        )
    )
    assert facts.entry_pay is True


@pytest.mark.parametrize(
    ("hire_day", "events", "patron_day"),
    [
        (1, (), date(2026, 2, 10)),
        (11, (), None),
        (1, (AbsenceEvent(date(2026, 2, 10), _D(1), suspends_accrual=True),), None),
    ],
    ids=["served", "before-hire", "suspended"],
)
def test_patron_permits_require_service_on_the_holiday(
    hire_day: int, events: tuple[WorkEvent, ...], patron_day: date | None
) -> None:
    """Logistica art. 60 c. 7: the replacement permits accrue on the served day."""
    employer = EmployerProfile(
        headcount=Headcount(20),
        patron_saint_day="02-10",
        options={"patron_permits": "permits"},
    )
    facts = _facts(
        _request(
            ccnl="logistica-trasporto-confetra-viaggiante",
            level="I110",
            employer=employer,
            employment_period=EmploymentPeriod(date(2026, 2, hire_day)),
            events=events,
        )
    )
    assert facts.patron == PatronDay(patron_day)
