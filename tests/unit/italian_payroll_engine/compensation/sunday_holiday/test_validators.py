"""Direct checks of the inputs needed to decide the holiday quota."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.compensation.meal.inputs import MealIndennityEvent
from italian_payroll_engine.compensation.sunday_holiday import validators
from italian_payroll_engine.compensation.sunday_holiday.models import AddedHolidays
from italian_payroll_engine.compensation.sunday_holiday.rules import clause_of
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employer.option.models import PATRON_PERMITS
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.types import RunKind
from tests.integration.italian_payroll_engine.compensation.sunday_holiday import (
    test_patron_option as patron_cases,
)
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
    from italian_payroll_engine.period.context.services import RunContext


def _with_clause(ctx: RunContext, clause: SundayHolidayPay | None) -> RunContext:
    """Use a controlled clause without editing bundled agreement data.

    Returns:
        The run context with that clause.
    """
    ccnl = ctx.contract.ccnl
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.model_copy(update={"sunday_holidays": clause})
    return replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"work_rules": rules})
        ),
    )


def _extra_month(ctx: RunContext) -> RunContext:
    """Set the payment kind consulted by the holiday validators.

    Returns:
        A context marked as a thirteenth-month run.
    """
    run = replace(ctx.payment.run_id, kind=RunKind.THIRTEENTH)
    return replace(ctx, payment=replace(ctx.payment, run_id=run))


def _assert_issue(
    issue: CalculationIssue | None,
    code: str,
    fact: str | None,
    status: CalculationStatus,
    cause: IssueCause,
    *,
    blocks: bool,
) -> None:
    """Check structured issue data independently of the notice text."""
    assert issue is not None
    assert (issue.code, issue.fact, issue.capability) == (code, fact, "sunday_holiday")
    assert (issue.status, issue.cause, issue.blocks) == (status, cause, blocks)


@pytest.mark.parametrize(
    ("month", "patron", "start", "rest", "choice", "expected"),
    [
        (9, "09-19", 19, Weekday.SUNDAY, None, True),
        (9, "09-19", 20, Weekday.SUNDAY, None, False),
        (8, "09-19", 1, Weekday.SUNDAY, None, False),
        (9, None, 1, Weekday.SUNDAY, None, False),
        (9, "09-21", 1, Weekday.MONDAY, None, True),
        (9, "09-21", 1, Weekday.SUNDAY, None, False),
        (9, "09-19", 1, Weekday.SUNDAY, "holiday", False),
    ],
)
def test_patron_choice(
    month: int,
    patron: str | None,
    start: int,
    rest: Weekday,
    choice: str | None,
    *,
    expected: bool,
) -> None:
    """Explain the omitted quota when the open choice affects this month."""
    request = _req(month, slug=patron_cases._SLUG, level="C3")
    ctx = build_context(
        replace(
            request,
            employer=replace(
                request.employer,
                patron_saint_day=patron,
                options={} if choice is None else {PATRON_PERMITS: choice},
            ),
            employment_period=EmploymentPeriod(date(2026, month, start)),
            weekly_rest_day=rest,
        ),
        patron_cases._RestDayClause(),
        bundled_policies(),
    )
    omitted_quota = "the coincidence quota of the patron saint holiday is left out"
    issue = validators.patron_option_issue(ctx)
    if expected:
        _assert_issue(
            issue,
            "option_patron_permits_unknown",
            "options",
            CalculationStatus.INCOMPLETE,
            IssueCause.FACT,
            blocks=True,
        )
        assert issue is not None
        assert f": {omitted_quota};" in issue.message
    else:
        assert issue is None


@pytest.mark.parametrize(
    ("day", "rest", "patron", "choice", "extra", "listed", "sunday_paid", "expected"),
    [
        (1, Weekday.THURSDAY, None, None, False, True, None, True),
        (31, Weekday.THURSDAY, None, "holiday", False, True, None, True),
        (2, Weekday.THURSDAY, None, None, False, True, None, False),
        (4, Weekday.THURSDAY, None, None, False, True, None, False),
        (31, Weekday.THURSDAY, "01-31", None, False, True, None, False),
        (31, Weekday.THURSDAY, None, "permits", False, True, None, False),
        (31, Weekday.THURSDAY, None, None, True, True, None, False),
        (31, Weekday.THURSDAY, None, None, False, False, None, False),
        pytest.param(
            4,
            Weekday.SUNDAY,
            None,
            None,
            False,
            True,
            (),
            False,
            id="sunday-override-excludes-patron",
        ),
        pytest.param(
            4,
            Weekday.SUNDAY,
            None,
            None,
            False,
            True,
            ("patron",),
            True,
            id="sunday-override-includes-patron",
        ),
    ],
)
def test_patron_day(
    day: int,
    rest: Weekday,
    patron: str | None,
    choice: str | None,
    *,
    extra: bool,
    listed: bool,
    sunday_paid: tuple[str, ...] | None,
    expected: bool,
) -> None:
    """Report an unstated patron day only if the clause pays it during employment."""
    request = _req(1, slug=patron_cases._SLUG, level="C3")
    ctx = build_context(request, patron_cases._NoDefault(), bundled_policies())
    clause = clause_of(ctx)
    assert clause is not None
    # January 2026 starts on Thursday and ends on Saturday.
    clause = clause.model_copy(
        update={
            "holidays": ("patron",) if listed else (),
            "on_rest_day": True,
            "on_saturday": True,
            "sunday_paid": sunday_paid,
        }
    )
    ctx = _with_clause(ctx, clause)
    employment_day = date(2026, 1, day)
    ctx = replace(
        ctx,
        request=replace(
            ctx.request,
            weekly_rest_day=rest,
            employment_period=EmploymentPeriod(employment_day, employment_day),
            employer=replace(
                ctx.request.employer,
                patron_saint_day=patron,
                options={} if choice is None else {PATRON_PERMITS: choice},
            ),
        ),
    )
    if extra:
        ctx = _extra_month(ctx)
    issue = validators._patron_day_issue(ctx)
    if expected:
        _assert_issue(
            issue,
            "patron_saint_day_unknown",
            "patron_saint_day",
            CalculationStatus.PROVISIONAL,
            IssueCause.FACT,
            blocks=False,
        )
    else:
        assert issue is None


def test_patron_notice_includes_unworked_weekdays() -> None:
    """Friday 2 January is neither rest day nor Saturday, but has no hours."""
    request = _req(1, slug=patron_cases._SLUG, level="C3")
    ctx = build_context(request, patron_cases._NoDefault(), bundled_policies())
    clause = clause_of(ctx)
    assert clause is not None
    ctx = _with_clause(
        ctx,
        clause.model_copy(
            update={
                "holidays": ("patron",),
                "unworked_day_levels": ("C3",),
            }
        ),
    )
    friday = date(2026, 1, 2)
    hours = (Decimal(8),) * 4 + (Decimal(0),) * 3
    ctx = replace(
        ctx,
        request=replace(
            ctx.request,
            employment_period=EmploymentPeriod(friday, friday),
            weekly_rest_day=Weekday.SUNDAY,
            work_pattern=WorkPattern(hours),
        ),
    )
    _assert_issue(
        validators._patron_day_issue(ctx),
        "patron_saint_day_unknown",
        "patron_saint_day",
        CalculationStatus.PROVISIONAL,
        IssueCause.FACT,
        blocks=False,
    )


@pytest.mark.parametrize(
    ("month", "section", "has_clause", "expected"),
    [
        (4, None, True, True),
        (3, None, True, False),
        (4, False, True, False),
        (4, True, True, False),
        (4, None, False, False),
    ],
)
def test_section(
    month: int, section: bool | None, *, has_clause: bool, expected: bool
) -> None:
    """A Saturday holiday distinguishes the ordinary and legacy sections."""
    request = _req(month, slug=patron_cases._SLUG, level="C3")
    ctx = build_context(
        replace(
            request,
            employer=replace(request.employer, legacy_section_applicable=section),
        ),
        BundledKnowledgeRepository(),
        bundled_policies(),
    )
    if not has_clause:
        ctx = _with_clause(ctx, None)
    issue = validators._section_issue(ctx)
    if expected:
        _assert_issue(
            issue,
            "missing_fact",
            "legacy_section_applicable",
            CalculationStatus.INCOMPLETE,
            IssueCause.FACT,
            blocks=True,
        )
    else:
        assert issue is None


@pytest.mark.parametrize(
    ("month", "start", "pattern", "level", "extra", "expected"),
    [
        (4, 25, None, "C3", False, True),
        (4, 26, None, "C3", False, False),
        (4, 1, WorkPattern(None, frozenset({4})), "C3", False, True),
        (4, 1, WorkPattern((Decimal(8),) * 5 + (Decimal(0),) * 2), "C3", False, False),
        (4, 1, None, "C2", False, False),
        (4, 1, None, "C3", True, False),
        (11, 1, None, "C3", False, False),
        (12, 1, None, "C3", False, False),
    ],
)
def test_weekday_hours(
    month: int,
    start: int,
    pattern: WorkPattern | None,
    level: str,
    *,
    extra: bool,
    expected: bool,
) -> None:
    """Only covered non-Sunday holidays at the configured level need hours."""
    ctx = build_context(_req(month), BundledKnowledgeRepository(), bundled_policies())
    clause = clause_of(ctx)
    assert clause is not None
    ctx = _with_clause(
        ctx,
        clause.model_copy(
            update={"holidays": ("04-25", "11-01"), "unworked_day_levels": ("C3",)}
        ),
    )
    ctx = replace(
        ctx,
        request=replace(
            ctx.request,
            work_pattern=pattern,
            level_code=level,
            employment_period=EmploymentPeriod(date(2026, month, start)),
        ),
    )
    if extra:
        ctx = _extra_month(ctx)
    issue = validators._weekdays_issue(ctx)
    if expected:
        _assert_issue(
            issue,
            "holiday_weekdays_unknown",
            "work_pattern",
            CalculationStatus.PROVISIONAL,
            IssueCause.FACT,
            blocks=False,
        )
    else:
        assert issue is None


@pytest.mark.parametrize(
    ("roles", "holidays", "shifts", "extra", "code", "fact", "cause"),
    [
        (
            None,
            ("11-01",),
            ("shift",),
            False,
            "sunday_holiday_shift_unknown",
            "roles",
            IssueCause.FACT,
        ),
        (
            frozenset({"shift", "driver"}),
            ("11-01",),
            ("shift",),
            False,
            "sunday_holiday_rest_day",
            None,
            IssueCause.CONDITION,
        ),
        (frozenset(), ("11-01",), ("shift",), False, None, None, None),
        (frozenset({"driver"}), ("11-01",), ("shift",), False, None, None, None),
        (None, (), ("shift",), False, None, None, None),
        (None, ("11-01",), (), False, None, None, None),
        (None, ("11-01",), ("shift",), True, None, None, None),
        (None, ("04-25",), ("shift",), False, None, None, None),
        (None, None, ("shift",), False, None, None, None),
    ],
)
def test_shift_roles(
    roles: frozenset[str] | None,
    holidays: tuple[str, ...] | None,
    shifts: tuple[str, ...],
    *,
    extra: bool,
    code: str | None,
    fact: str | None,
    cause: IssueCause | None,
) -> None:
    """A statutory holiday cannot cause the shift notice."""
    request = _req(11)
    ctx = build_context(request, BundledKnowledgeRepository(), bundled_policies())
    clause = clause_of(ctx)
    assert clause is not None
    configured = (
        None
        if holidays is None
        else clause.model_copy(
            update={"holidays": holidays, "statutory_only_roles": shifts}
        )
    )
    ctx = _with_clause(ctx, configured)
    ctx = replace(ctx, request=replace(ctx.request, roles=roles))
    if extra:
        ctx = _extra_month(ctx)
    if holidays == ("04-25",):
        ctx = replace(
            ctx,
            request=replace(
                ctx.request,
                period_id=replace(ctx.request.period_id, year=2027, month=4),
                payment_date=date(2027, 4, 27),
            ),
        )
    issue = validators._shift_issue(ctx)
    if code is None:
        assert issue is None
    else:
        assert cause is not None
        _assert_issue(
            issue, code, fact, CalculationStatus.PROVISIONAL, cause, blocks=False
        )


@pytest.mark.parametrize("starts", [1, 2, None])
def test_shift_notice_checks_the_dated_clause(starts: int | None) -> None:
    """A November 1 holiday starts paying that day, not the next day."""
    ctx = build_context(_req(11), BundledKnowledgeRepository(), bundled_policies())
    ctx = replace(ctx, request=replace(ctx.request, roles=None))
    if starts is None:
        ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": None})
        ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    else:
        clause = clause_of(ctx)
        assert clause is not None
        addition = AddedHolidays(valid_from=date(2026, 11, starts), holidays=("11-01",))
        ctx = _with_clause(
            ctx,
            clause.model_copy(
                update={
                    "holidays": (),
                    "added_from": (addition,),
                    "statutory_only_roles": ("shift",),
                }
            ),
        )
    issue = validators._shift_issue(ctx)
    if starts == 1:
        _assert_issue(
            issue,
            "sunday_holiday_shift_unknown",
            "roles",
            CalculationStatus.PROVISIONAL,
            IssueCause.FACT,
            blocks=False,
        )
    else:
        assert issue is None


@pytest.mark.parametrize("extra", [False, True])
def test_issue_slots(monkeypatch: pytest.MonkeyPatch, *, extra: bool) -> None:
    """Forward the current run facts to each delegated notice, in order."""
    ctx = build_context(
        _req(11, MealIndennityEvent(date(2026, 11, 3), 1)),
        BundledKnowledgeRepository(),
        bundled_policies(),
    )
    assert ctx.request.events
    if extra:
        ctx = _extra_month(ctx)
    local = [Mock(return_value=Mock(spec=CalculationIssue)) for _name in range(5)]
    for name, check in zip(
        (
            "patron_option_issue",
            "_patron_day_issue",
            "_section_issue",
            "_weekdays_issue",
            "_shift_issue",
        ),
        local,
        strict=True,
    ):
        monkeypatch.setattr(validators, name, check)
    suspension, former, banked = (
        Mock(return_value=Mock(spec=CalculationIssue)) for _ in range(3)
    )
    monkeypatch.setattr(validators, "suspension_issue", suspension)
    monkeypatch.setattr(validators, "former_day_issue", former)
    monkeypatch.setattr(validators, "banked_day_issue", banked)
    issues = validators.sunday_holiday_issues(ctx)
    assert issues[:5] == tuple(check.return_value for check in local)
    for check in local:
        check.assert_called_once_with(ctx)
    if extra:
        assert issues[5:] == (None, None, None)
        for check in (suspension, former, banked):
            check.assert_not_called()
    else:
        assert issues[5:] == (
            suspension.return_value,
            former.return_value,
            banked.return_value,
        )
        clause = clause_of(ctx)
        suspension.assert_called_once_with(
            clause,
            [("11-01", date(2026, 11, 1)), ("11-04", date(2026, 11, 1))],
            ctx.request.events,
            "sunday_holiday",
        )
        former.assert_called_once_with(ctx, clause, "sunday_holiday")
        banked.assert_called_once_with(ctx, clause, "sunday_holiday")
