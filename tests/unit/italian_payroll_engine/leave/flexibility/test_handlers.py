"""A week of flexibility decides ``leave``: no pay, a permit credited."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.flexibility.handlers import (
    PROGRAMME_UNSTATED,
    _handle_flexibility_week,
)
from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from italian_payroll_engine.leave.flexibility.rules import with_grade_week
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.working_time.subsector.rules import with_subsector

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_EVENT = FlexibilityWeekEvent(date(2026, 3, 9), Decimal(46))


def _ctx(terms: LeaveTerms | None) -> _EventHandlerCtx:
    return cast("_EventHandlerCtx", SimpleNamespace(leave=terms))


def test_a_week_of_studi_earns_an_hour() -> None:
    """Studi art. 92: 46 hours earn 60 minutes, final, nothing paid."""
    work = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert work is not None
    rules = work.leave_rules
    assert rules is not None
    effect = _handle_flexibility_week(_EVENT, _ctx(LeaveTerms(rules, "ccnl/s", "3")))

    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "flexibility_week",
        Decimal(0),
    )
    assert decision.rule == "ccnl/s:work_rules.leave_rules.flexibility"
    assert decision.inputs == {"hours_worked": Decimal(46), "permit_hours": Decimal(1)}


def test_a_ccnl_without_flexibility_is_incomplete() -> None:
    """No flexibility rule, or no leave rules at all."""
    rules = LeaveRules(default_annual_days=Decimal(26))
    for terms in (LeaveTerms(rules, "ccnl/x", "1"), None):
        (decision,) = _handle_flexibility_week(_EVENT, _ctx(terms)).decisions
        assert (decision.status, decision.reason_code) == (
            CalculationStatus.INCOMPLETE,
            "flexibility_not_modelled",
        )
        assert decision.inputs["permit_hours"] == Decimal(0)


def _fimaa() -> LeaveTerms:
    ccnl, _ = with_subsector(
        load_ccnl("commercio-confcommercio"), "agenti_immobiliari", None, level_code="4"
    )
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None
    return LeaveTerms(work.leave_rules, "ccnl/c", "1")


def _week(worked: str, programme: str | None) -> FlexibilityWeekEvent:
    limit = None if programme is None else Decimal(programme)
    return FlexibilityWeekEvent(date(2026, 3, 9), Decimal(worked), limit)


@pytest.mark.parametrize(
    ("worked", "programme", "minutes", "notice"),
    [
        ("42", "48", 70, False),
        ("44", "48", 70, False),
        ("48", "48", 70, False),
        ("42", "44", 45, False),
        ("44", "44", 45, False),
        ("40", "48", 0, False),
        ("40", None, 0, False),
        ("40.5", None, 45, True),
        ("44", None, 45, True),
        ("44.5", None, 70, False),
        ("49", None, 0, False),
    ],
)
def test_the_programme_sets_the_permit_of_a_fimaa_week(
    worked: str, programme: str | None, minutes: int, *, notice: bool
) -> None:
    """FIMAA art. 5: 45 minutes under point 1, 70 under point 2, whatever the week."""
    effect = _handle_flexibility_week(_week(worked, programme), _ctx(_fimaa()))

    assert effect.decisions[0].inputs["permit_hours"] == Decimal(minutes) / 60
    assert [i.code for i in effect.issues] == [PROGRAMME_UNSTATED] * notice
    for issue in effect.issues:
        assert (issue.capability, issue.status, issue.blocks) == (
            "leave",
            CalculationStatus.PROVISIONAL,
            False,
        )
        assert issue.message == (
            "the week of 2026-03-09 is credited 45 minutes of permit, the least of "
            "the programmes of flexibility it can be of; another owes 70: state "
            "FlexibilityWeekEvent.programme_hours"
        )


@pytest.mark.parametrize(
    ("worked", "programme", "reason"),
    [
        ("42", "46", "the programmes of the CCNL reach 44 hours, 48 hours"),
        ("45", "44", "the week has 45 hours, over its programme"),
    ],
)
def test_a_programme_the_ccnl_does_not_have_is_refused(
    worked: str, programme: str, reason: str
) -> None:
    """The limit is one of the two programmes, and the week is within it."""
    with pytest.raises(InvalidInputError) as raised:
        _handle_flexibility_week(_week(worked, programme), _ctx(_fimaa()))

    assert str(raised.value) == (
        f"FlexibilityWeekEvent.programme_hours {programme}: {reason}"
    )
    assert raised.value.field == "FlexibilityWeekEvent.programme_hours"
    assert raised.value.feature == "leave"


def test_a_programme_is_refused_where_the_hours_of_the_week_decide() -> None:
    """Studi art. 92 reads the hours of the week; no rule reads none."""
    work = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert work is not None
    assert work.leave_rules is not None
    for terms in (LeaveTerms(work.leave_rules, "ccnl/s", "3"), None):
        with pytest.raises(InvalidInputError, match="sets no permit by the programme"):
            _handle_flexibility_week(_week("42", "48"), _ctx(terms))


def test_a_programme_of_no_hours_is_refused() -> None:
    """The limit is above 0."""
    with pytest.raises(InvalidInputError, match="programme_hours"):
        _week("42", "0")


def _tds() -> LeaveTerms:
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.leave_rules is not None
    return LeaveTerms(work.leave_rules, "ccnl/c", "1")


@pytest.mark.parametrize(
    ("worked", "hours", "weeks", "field", "reason"),
    [
        (
            "44",
            None,
            20,
            "programme_weeks 20",
            (
                "the programmes of the CCNL reach 44 hours for 16 weeks, 44 hours for "
                "24 weeks, 48 hours for 16 weeks, 48 hours for 24 weeks"
            ),
        ),
        (
            "44",
            "46",
            24,
            "programme_hours 46",
            (
                "the programmes of the CCNL reach 44 hours for 16 weeks, 44 hours for "
                "24 weeks, 48 hours for 16 weeks, 48 hours for 24 weeks"
            ),
        ),
        (
            "50",
            None,
            16,
            "programme_weeks 16",
            "the week has 50 hours, over its programme",
        ),
        (
            "46",
            "44",
            24,
            "programme_hours 44",
            "the week has 46 hours, over its programme",
        ),
    ],
)
def test_the_weeks_of_the_programme_are_checked(
    worked: str, hours: str | None, weeks: int, field: str, reason: str
) -> None:
    """Commercio arts. 140-142: 16 or 24 weeks, up to 44 or 48 hours."""
    limit = None if hours is None else Decimal(hours)
    week = FlexibilityWeekEvent(date(2026, 3, 9), Decimal(worked), limit, weeks)
    with pytest.raises(InvalidInputError) as raised:
        _handle_flexibility_week(week, _ctx(_tds()))
    assert str(raised.value) == f"FlexibilityWeekEvent.{field}: {reason}"
    assert raised.value.field == f"FlexibilityWeekEvent.{field.split(maxsplit=1)[0]}"


@pytest.mark.parametrize(
    ("worked", "least", "most", "asked"),
    [
        (
            "44",
            "0",
            "70",
            (
                "FlexibilityWeekEvent.programme_hours and "
                "FlexibilityWeekEvent.programme_weeks"
            ),
        ),
        ("46", "45", "70", "FlexibilityWeekEvent.programme_weeks"),
    ],
)
def test_the_notice_names_what_changes_the_permit(
    worked: str, least: str, most: str, asked: str
) -> None:
    """Up to 44 hours both facts are open, over 44 only the weeks."""
    (issue,) = _handle_flexibility_week(_week(worked, None), _ctx(_tds())).issues
    assert issue.message == (
        f"the week of 2026-03-09 is credited {least} minutes of permit, the least of "
        f"the programmes of flexibility it can be of; another owes {most}: state "
        f"{asked}"
    )


@pytest.mark.parametrize(
    ("grade", "normal"),
    [
        ("D3", 36),
        ("DS3", 36),
        ("D4", 38),
        ("DS4", 38),
        ("E", 38),
        ("E1", 38),
        ("E2", 38),
    ],
)
@pytest.mark.parametrize("hours", [36, 37, 38, 39, 44])
def test_hospital_grade_week_controls_overtime_exemption(
    grade: str, normal: int, hours: int
) -> None:
    """Use the contractual grade week, credit zero permits and zero pay."""
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    assert work.leave_rules is not None
    day = date(2026, 3, 9)
    terms = LeaveTerms(
        with_grade_week(work.leave_rules, work, grade, day), "ccnl/h", "1"
    )
    event = FlexibilityWeekEvent(day, Decimal(hours), programme_high_months=4)
    effect = _handle_flexibility_week(event, _ctx(terms))
    (decision,) = effect.decisions
    assert decision.inputs == {
        "hours_worked": Decimal(hours),
        "permit_hours": Decimal(0),
        "normal_weekly_hours": Decimal(normal),
        "planned_excess_hours": Decimal(max(0, hours - normal)),
    }
    assert decision.amount == Decimal(0)
    assert not effect.issues


@pytest.mark.parametrize(
    ("hours", "weeks", "months", "bad_field", "notices"),
    [
        ("27.99", None, None, "hours_worked", []),
        ("28", None, None, None, []),
        ("44", 17, None, None, []),
        ("44", 18, None, "programme_weeks", []),
        ("44.01", None, 4, "hours_worked", []),
        ("44", None, 5, "programme_high_months", []),
        ("44", None, 4, None, []),
        ("44", None, None, None, ["flexibility_high_duration_unstated"]),
    ],
)
def test_hospital_schedule_respects_hours_and_duration_limits(
    hours: str,
    weeks: int | None,
    months: int | None,
    bad_field: str | None,
    notices: list[str],
) -> None:
    """Only a certified upper period within four months supports the exemption."""
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    terms = LeaveTerms(work.leave_rules, "ccnl/h", "1")
    day = date(2026, 3, 9)
    event = FlexibilityWeekEvent(
        day, Decimal(hours), programme_weeks=weeks, programme_high_months=months
    )
    if bad_field is not None:
        with pytest.raises(InvalidInputError) as raised:
            _handle_flexibility_week(event, _ctx(terms))
        assert raised.value.field == f"FlexibilityWeekEvent.{bad_field}"
    else:
        effect = _handle_flexibility_week(event, _ctx(terms))
        assert [x.code for x in effect.issues] == notices
        assert effect.decisions[0].inputs["normal_weekly_hours"] == Decimal(36)


def test_grade_week_is_not_inferred_without_a_contractual_schedule() -> None:
    """Keep the normal week unchanged unless the rule and its week are known."""
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    assert work.leave_rules is not None
    assert work.time_supplements is not None
    rules = work.leave_rules
    day = date(2026, 3, 9)
    assert (
        with_grade_week(
            rules, work.model_copy(update={"time_supplements": None}), "D4", day
        )
        is rules
    )
    no_week = work.time_supplements.model_copy(update={"normal_week": None})
    assert (
        with_grade_week(
            rules, work.model_copy(update={"time_supplements": no_week}), "D4", day
        )
        is rules
    )
    earlier = with_grade_week(rules, work, "D", date(1900, 1, 1))
    assert earlier.flexibility is not None
    assert earlier.flexibility.normal_weekly_hours == Decimal(36)


def test_a_programme_of_no_weeks_is_refused() -> None:
    """At least one week."""
    with pytest.raises(InvalidInputError) as raised:
        FlexibilityWeekEvent(date(2026, 3, 9), Decimal(42), None, 0)
    assert raised.value.field == "FlexibilityWeekEvent.programme_weeks"
    assert raised.value.feature == "leave"
    week = FlexibilityWeekEvent(date(2026, 3, 9), Decimal(42), None, 1)
    assert week.programme_weeks == 1


def test_the_decision_cites_the_clause_of_the_ccnl() -> None:
    """The rule, its version and the source are those of the terms."""
    terms = _tds()
    (decision,) = _handle_flexibility_week(_week("46", "48"), _ctx(terms)).decisions
    assert terms.rules is not None
    assert terms.rules.flexibility is not None
    assert decision.capability == "leave"
    assert decision.rule_version == "1"
    assert decision.source == terms.rules.flexibility.provenance.location


def test_a_week_without_leave_terms_names_the_path_and_no_version() -> None:
    """Nothing to cite: the path of the rule alone, of unknown version."""
    (decision,) = _handle_flexibility_week(_EVENT, _ctx(None)).decisions
    assert decision.capability == "leave"
    assert decision.rule == "work_rules.leave_rules.flexibility"
    assert decision.rule_version == "unknown"
    assert decision.source is None


@pytest.mark.parametrize(
    ("hours", "weeks", "asked"),
    [("48", None, "programme_weeks"), (None, 24, "programme_hours")],
)
def test_the_notice_asks_only_for_the_fact_left_open(
    hours: str | None, weeks: int | None, asked: str
) -> None:
    """42 hours: 45 or 70 minutes for a limit of 48, and for 24 weeks."""
    limit = None if hours is None else Decimal(hours)
    week = FlexibilityWeekEvent(date(2026, 3, 9), Decimal(42), limit, weeks)
    effect = _handle_flexibility_week(week, _ctx(_tds()))
    (issue,) = effect.issues
    assert effect.decisions[0].inputs["permit_hours"] == Decimal("0.75")
    assert issue.message.endswith(
        f"is credited 45 minutes of permit, the least of the programmes of "
        f"flexibility it can be of; another owes 70: state "
        f"FlexibilityWeekEvent.{asked}"
    )
