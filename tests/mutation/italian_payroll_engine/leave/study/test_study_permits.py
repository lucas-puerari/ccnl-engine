"""The hours of the paid study permits against the CCNL allowance.

Commercio (2026 text): art. 169 c. 2, 40 hours a year to prepare the exams;
art. 174, at most 150 hours a head in three years; art. 95 sizes both for a
part-time worker by art. 88, the reduced over the full weekly hours: at 20
of 40 hours, 20 a year and 75 in three years; at 30 of 40, 30 and 112.5.
The hours are in the monthly pay: level 4 in March 2026, 1,783.75.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.study.handlers import _handle_study_permit
from italian_payroll_engine.leave.study.validators import study_permit_errors
from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)
_HIRED = date(2026, 1, 1)
_PAY = Decimal("1783.75")
_EXAM = StudyPermitKind.EXAM_PREPARATION
_STUDY = StudyPermitKind.RIGHT_TO_STUDY
_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(_HIRED, None),
    seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
    pension_fund=NoPensionFund(),
    roles=frozenset(),
)
_EMPLOYER = EmployerProfile(headcount=Headcount(20), provincial_pay_element=False)


def _part_time(hours: int) -> Employment:
    return replace(
        _EMPLOYMENT,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )


def _run(*events: object, employment: Employment = _EMPLOYMENT) -> PeriodResult:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=_EMPLOYER,
            facts=PeriodFacts(events=events),  # type: ignore[arg-type]
        )
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("kind", "hours"), [(_EXAM, 40), (_STUDY, 150)])
def test_the_whole_allowance_keeps_the_month_whole(
    kind: StudyPermitKind, hours: int
) -> None:
    """Every hour granted, in one month: gross and net do not move."""
    plain = _run()
    result = _run(StudyPermitEvent(_DAY, kind, Decimal(hours)))

    assert result.period_gross == plain.period_gross == _PAY
    assert result.period_net == plain.period_net
    assert result.ledger_entries == plain.ledger_entries


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("weekly", "kind", "granted", "years"),
    [
        (40, _EXAM, "40", 1),
        (20, _EXAM, "20", 1),
        (30, _EXAM, "30", 1),
        (40, _STUDY, "150", 3),
        (20, _STUDY, "75", 3),
        (30, _STUDY, "112.5", 3),
    ],
)
def test_a_part_timer_has_the_hours_in_proportion(
    weekly: int, kind: StudyPermitKind, granted: str, years: int
) -> None:
    """The last hour granted passes, a quarter of an hour more is refused."""
    employment = _part_time(weekly)
    hours, before = Decimal(granted) - 4, Decimal(4)
    result = _run(StudyPermitEvent(_DAY, kind, hours, before), employment=employment)
    (decision,) = [
        d
        for d in result.decisions
        if d.capability == "leave" and d.rule.endswith(f"study_permits.{kind}")
    ]

    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "paid_in_monthly_pay"
    assert decision.amount == 0
    assert decision.inputs == {
        "kind": str(kind),
        "hours": hours,
        "hours_taken_before": before,
        "hours_granted": Decimal(granted),
        "years": Decimal(years),
    }
    assert decision.source is not None
    assert "Art. 95" in str(decision.source.section)
    over = StudyPermitEvent(_DAY, kind, hours + Decimal("0.25"), before)
    with pytest.raises(InvalidInputError):
        _run(over, employment=employment)


def _ctx(ccnl: object, ratio: Decimal | None = None) -> SimpleNamespace:
    return SimpleNamespace(
        hourly=SimpleNamespace(
            ccnl=ccnl, ruleset="ccnl/x", version="7", rule_of=lambda p: f"ccnl/x:{p}"
        ),
        leave=SimpleNamespace(part_time_ratio=ratio),
    )


def test_hours_past_the_allowance_are_refused() -> None:
    """The refusal gives the hours left and what the excess can be."""
    ccnl = load_ccnl("commercio-confcommercio")
    event = StudyPermitEvent(_DAY, _EXAM, Decimal(9), Decimal(12))
    with pytest.raises(InvalidInputError) as caught:
        _handle_study_permit(event, _ctx(ccnl, Decimal("0.5")))  # type: ignore[arg-type]
    error = caught.value

    assert str(error) == (
        "StudyPermitEvent of 2026-03-10: 9 hours of exam_preparation against 8.0 left "
        "of the 20.0 the CCNL pays the worker in 1 year(s)"
    )
    assert error.field == "StudyPermitEvent.hours"
    assert error.feature == "leave"
    assert error.remediation == (
        "State the hours past the allowance as a LeaveTakenEvent or an AbsenceEvent."
    )


def test_an_allowance_already_passed_leaves_nothing() -> None:
    """45 hours taken before the hours were halved leave none, not -25."""
    ccnl = load_ccnl("commercio-confcommercio")
    event = StudyPermitEvent(_DAY, _EXAM, Decimal(1), Decimal(45))
    with pytest.raises(InvalidInputError, match="against 0 left"):
        _handle_study_permit(event, _ctx(ccnl, Decimal("0.5")))  # type: ignore[arg-type]


def test_without_leave_terms_the_worker_is_full_time() -> None:
    """The ratio comes with the leave terms; the decision cites the CCNL."""
    ctx = _ctx(load_ccnl("commercio-confcommercio"))
    ctx.leave = None
    effect = _handle_study_permit(
        StudyPermitEvent(_DAY, _EXAM, Decimal(40)),
        ctx,  # type: ignore[arg-type]
    )
    (decision,) = effect.decisions

    assert decision.rule == "ccnl/x:work_rules.study_permits.exam_preparation"
    assert decision.rule_version == "7"
    assert (effect.items, effect.intents) == ([], [])


def test_an_allowance_not_in_proportion_stays_whole() -> None:
    """The proportion is a clause of the CCNL, not of the engine."""
    rules = load_ccnl("commercio-confcommercio").work_rules
    assert rules is not None
    assert rules.study_permits is not None
    allowance = rules.study_permits.exam_preparation
    assert allowance is not None
    flat = allowance.model_copy(update={"part_time_proportional": False})

    assert allowance.hours_for(Decimal("0.5")) == 20
    assert allowance.hours_for(None) == 40
    assert flat.hours_for(Decimal("0.5")) == 40


def test_an_allowance_requires_exactly_one_limit() -> None:
    """Neither limit and two limits both make an ambiguous entitlement."""
    rules = load_ccnl("tessile-smi").work_rules
    assert rules is not None
    assert rules.study_permits is not None
    allowance = rules.study_permits.university_exam
    assert allowance is not None
    for hours in (None, Decimal(150)):
        with pytest.raises(ValueError, match="exactly one hours limit"):
            type(allowance).model_validate({
                **allowance.model_dump(),
                "hours": hours,
                "per_event_hours": None if hours is None else Decimal(8),
            })


def test_per_exam_hours_are_prorated_without_an_annual_limit() -> None:
    """Eight hours per exam remain eight without a proportionality clause."""
    rules = load_ccnl("tessile-smi").work_rules
    assert rules is not None
    assert rules.study_permits is not None
    allowance = rules.study_permits.university_exam
    assert allowance is not None
    assert allowance.hours is None
    assert allowance.per_event_hours == Decimal(8)
    assert allowance.hours_for(None) == Decimal(8)
    assert allowance.hours_for(Decimal("0.5")) == Decimal(8)
    proportional = allowance.model_copy(update={"part_time_proportional": True})
    assert proportional.hours_for(Decimal("0.5")) == Decimal(4)


@pytest.mark.parametrize("ccnl", [None, "no-rules", "none", "one"])
def test_a_ccnl_without_the_allowance_refuses_the_event(ccnl: str | None) -> None:
    """No CCNL, no work rules, no study permits, or not of that kind."""
    loaded = None if ccnl is None else load_ccnl("commercio-confcommercio")
    if loaded is not None:
        rules = loaded.work_rules
        assert rules is not None
        assert rules.study_permits is not None
        permits = {
            "none": None,
            "one": rules.study_permits.model_copy(update={"exam_preparation": None}),
        }
        left = (
            None
            if ccnl == "no-rules"
            else rules.model_copy(update={"study_permits": permits[str(ccnl)]})
        )
        loaded = loaded.model_copy(update={"work_rules": left})
    with pytest.raises(InvalidInputError) as caught:
        _handle_study_permit(
            StudyPermitEvent(_DAY, _EXAM, Decimal(1)),
            _ctx(loaded),  # type: ignore[arg-type]
        )
    assert str(caught.value) == (
        "StudyPermitEvent: the CCNL (ccnl/x) has no exam_preparation allowance in the "
        "engine"
    )
    assert caught.value.field == "StudyPermitEvent.kind"
    assert caught.value.feature == "leave"


@pytest.mark.parametrize(
    ("values", "field"),
    [
        (("2026-03-10", "exam_preparation", Decimal(1)), "event_date"),
        ((_DAY, "holiday", Decimal(1)), "kind"),
        ((_DAY, "exam_preparation", Decimal(0)), "hours"),
        ((_DAY, "exam_preparation", 8), "hours"),
        ((_DAY, "exam_preparation", Decimal(1), Decimal(-1)), "hours_taken_before"),
        ((_DAY, "exam_preparation", Decimal(1), None), "hours_taken_before"),
    ],
)
def test_a_malformed_event_is_refused(values: tuple[object, ...], field: str) -> None:
    """Each field is checked and named."""
    with pytest.raises(InvalidInputError, match=rf"StudyPermitEvent\.{field}\b") as e:
        StudyPermitEvent(*values)  # type: ignore[arg-type]
    assert e.value.feature == "leave"


def test_the_kind_is_read_from_its_code() -> None:
    """A caller may pass the code; no hour was taken before by default."""
    event = StudyPermitEvent(_DAY, "right_to_study", Decimal(1))  # type: ignore[arg-type]
    assert event.kind is _STUDY
    assert event.hours_taken_before == 0


def test_a_permit_counts_the_earlier_ones_of_its_kind() -> None:
    """30 hours in January: a permit of March states 30 or more before it."""
    january = StudyPermitEvent(date(2026, 1, 12), _EXAM, Decimal(30))
    alone = StudyPermitEvent(_DAY, _EXAM, Decimal(8))
    chained = replace(alone, hours_taken_before=Decimal(30))
    later = StudyPermitEvent(date(2026, 5, 4), _EXAM, Decimal(1), Decimal(37))

    assert study_permit_errors((january, chained)) == ()
    assert study_permit_errors((alone, january)) == (
        (
            "StudyPermitEvent of 2026-03-10: earlier exam_preparation permits hold "
            "30 hours, and hours_taken_before states 0; a permit counts the hours "
            "before it"
        ),
    )
    assert len(study_permit_errors((january, chained, later))) == 1
    assert len(study_permit_errors((january, january))) == 1
    # Another kind, another year, no permit at all.
    assert study_permit_errors((january, replace(alone, kind=_STUDY))) == ()
    assert (
        study_permit_errors((january, replace(alone, event_date=date(2027, 3, 1))))
        == ()
    )
    assert study_permit_errors(("other",)) == ()


def test_same_day_permits_chain_in_the_order_of_their_count() -> None:
    """Two permits of one day, listed the later first."""
    first = StudyPermitEvent(_DAY, _EXAM, Decimal(2))
    second = StudyPermitEvent(_DAY, _EXAM, Decimal(3), Decimal(2))
    assert study_permit_errors((second, first)) == ()


@pytest.mark.parametrize(
    ("kind", "first", "second", "shared"),
    [
        # Within the three years from 1 October 2024 to 30 September 2027.
        (_STUDY, date(2026, 9, 30), date(2026, 10, 1), True),
        (_STUDY, date(2026, 12, 31), date(2027, 1, 1), True),
        (_STUDY, date(2024, 10, 1), date(2027, 9, 30), True),
        (_STUDY, date(2027, 9, 30), date(2027, 10, 1), False),
        (_STUDY, date(2024, 9, 30), date(2024, 10, 1), False),
        (_EXAM, date(2027, 9, 30), date(2027, 10, 1), True),
        (_EXAM, date(2026, 12, 31), date(2027, 1, 1), False),
    ],
)
def test_the_period_an_allowance_is_for(
    kind: StudyPermitKind, first: date, second: date, shared: bool
) -> None:
    """Art. 174: three years at a time from 1 October 1976; art. 169: a year."""
    permits = (
        StudyPermitEvent(first, kind, Decimal(10)),
        StudyPermitEvent(second, kind, Decimal(10)),
    )
    assert bool(study_permit_errors(permits)) is shared


def test_unstated_full_time_hours_block_the_run() -> None:
    """Without the full week the proportion is unknown: the run is not final."""
    unknown = replace(_EMPLOYMENT, weekly_hours=WeeklyHours(Decimal(20)))
    result = _run(StudyPermitEvent(_DAY, _EXAM, Decimal(40)), employment=unknown)
    blockers = {i.fact for i in result.issues if i.blocks}

    assert "full_time_weekly_hours" in blockers


def test_a_run_and_a_plan_refuse_permits_that_do_not_chain() -> None:
    """Two events of 40 hours each would pass one by one."""
    event = StudyPermitEvent(_DAY, _EXAM, Decimal(40))
    with pytest.raises(InvalidInputError, match="a permit counts the hours before it"):
        _run(event, event)
    january = StudyPermitEvent(date(2026, 1, 12), _EXAM, Decimal(40))
    with pytest.raises(InvalidInputError, match="a permit counts the hours before it"):
        CompetenceYearPlan(
            year=2026,
            employment=_EMPLOYMENT,
            employer=_EMPLOYER,
            periods={
                1: PeriodFacts(events=(january,)),
                3: PeriodFacts(events=(event,)),
            },
        )
