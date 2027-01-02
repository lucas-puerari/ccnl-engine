"""The hours bank of medical visits: facts asked, excess refused."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.events import MedicalVisitEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    WeeklyHours,
)
from italian_payroll_engine.leave.term.models import TermLeaveDates
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import event_hourly_terms
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.medical.handlers import (
    _limit_issues,
    handle_medical_visit,
)
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_DAY = date(2026, 3, 2)


@pytest.mark.parametrize(
    ("used", "hours", "named"),
    [
        (None, Decimal(2), "used_hours"),
        (Decimal(2), None, "daily_hours"),
        (None, None, "used_hours, daily_hours"),
    ],
)
def test_unstated_hours_are_asked_and_nothing_blocks(
    used: Decimal | None, hours: Decimal | None, named: str
) -> None:
    """Only with a bank to check."""
    event = MedicalVisitEvent(_DAY, hours=hours, used_hours=used)

    (issue,) = _limit_issues(event, Decimal(18), "art. 1")

    assert issue.code == "medical_visit_hours_unstated"
    assert issue.message.startswith(f"State MedicalVisitEvent.{named} to check")
    assert not issue.blocks
    assert issue.blocks is False
    assert issue.capability == "sickness"


@pytest.mark.parametrize(("hours", "exceeded"), [("6", False), ("6.5", True)])
def test_hours_past_the_bank_block(hours: str, exceeded: bool) -> None:
    """12 used and a bank of 18."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(hours), used_hours=Decimal(12))

    issues = _limit_issues(event, Decimal(18), "art. 1")

    assert [(i.code, i.blocks) for i in issues] == (
        [("medical_visit_hours_exceeded", True)] if exceeded else []
    )
    assert all(i.status is CalculationStatus.INCOMPLETE for i in issues)
    assert [i.capability for i in issues] == (["sickness"] if exceeded else [])


def _context(*, hours_are_days: bool = True) -> _EventHandlerCtx:
    work = present(load_ccnl("enti-ricerca-aran").work_rules)
    clause = present(work.sickness_rules)
    if not hours_are_days:
        counts = present(clause.cumulation).model_copy(
            update={"medical_visit_hours_per_day": None}
        )
        clause = clause.model_copy(update={"cumulation": counts})
    rules = SickPayRules(load_sick_pay_rates(), True, clause)
    ctx = SimpleNamespace(
        sickness=SicknessTerms(rules=rules),
        hourly=SimpleNamespace(level_code="III", ruleset="ccnl/x", version="1"),
        fixed_term_leave=None,
    )
    return cast("_EventHandlerCtx", ctx)


def test_a_visit_past_the_bank_posts_nothing() -> None:
    """The blocker is all the run gets."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(2), used_hours=Decimal(18))

    effect = handle_medical_visit(event, _context())

    assert [i.code for i in effect.issues] == ["medical_visit_hours_exceeded"]
    assert effect.decisions == []


def test_hours_that_are_no_sick_days_keep_the_monthly_pay() -> None:
    """The CCNL does not turn appointment hours into days: nothing is deducted."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(2), used_hours=Decimal(0))

    effect = handle_medical_visit(event, _context(hours_are_days=False))

    assert (effect.items, effect.intents) == ([], [])
    assert [d.reason_code for d in effect.decisions] == ["medical_visit_hourly"]
    assert effect.decisions[0].amount is None


def _context_for_request(request: PeriodCalculationRequest) -> _EventHandlerCtx:
    """Build the handler terms without calculating a payslip.

    Returns:
        The event context for the worker and employment dates in the request.
    """
    run = build_context(request, bundled_repository(), bundled_policies())
    ctx = event_context(
        run.cp,
        request.payment_date,
        run.resolver,
        run.policy_context,
        FringeThreshold(Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"),
    )
    term = request.contract_type
    dates = request.employment_period
    return replace(
        ctx,
        hourly=event_hourly_terms(run),
        sickness=sickness_terms(run),
        fixed_term_leave=TermLeaveDates(dates.started_on if dates else None, term)
        if isinstance(term, FixedTerm)
        else None,
    )


@pytest.mark.parametrize(
    ("weekly", "term_end", "expected"),
    [
        pytest.param(18, None, Decimal(9), id="half-time"),
        pytest.param(36, date(2026, 8, 1), Decimal(11), id="fixed-term"),
    ],
)
def test_visit_decision_records_the_adjusted_bank(
    weekly: int, term_end: date | None, expected: Decimal
) -> None:
    """Sanità: 18 * 18/36 = 9 h; Art. 51: 18 * 213/365 rounds up to 11 h."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(2), used_hours=Decimal(0))
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(started_on=date(2026, 1, 1)),
        contract_type=FixedTerm(term_ends_on=term_end) if term_end else Permanent(),
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        events=(event,),
    )

    effect = handle_medical_visit(event, _context_for_request(request))

    assert effect.issues == []
    (decision,) = effect.decisions
    assert decision.inputs["hours_limit"] == expected


def test_an_empty_bank_blocks_even_with_the_hours_used_unstated() -> None:
    """A term too short for a bank: 2 hours exceed it, nothing else to ask."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(2))

    (issue,) = _limit_issues(event, Decimal(0), "art. 1")

    assert (issue.code, issue.status, issue.blocks) == (
        "medical_visit_hours_exceeded",
        CalculationStatus.INCOMPLETE,
        True,
    )


@pytest.mark.parametrize(
    ("started", "term"),
    [
        pytest.param(None, FixedTerm(term_ends_on=date(2026, 8, 1)), id="no-hire"),
        pytest.param(date(2026, 1, 1), FixedTerm(), id="no-end"),
    ],
)
def test_an_undated_term_keeps_the_annual_bank_with_a_notice(
    started: date | None, term: FixedTerm
) -> None:
    """Without the agreed dates the 18 annual hours stand and nothing blocks."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(2), used_hours=Decimal(0))
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        employer=EmployerProfile(headcount=Headcount(20)),
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        events=(event,),
    )
    ctx = replace(
        _context_for_request(request), fixed_term_leave=TermLeaveDates(started, term)
    )

    effect = handle_medical_visit(event, ctx)

    (notice,) = effect.issues
    assert notice.code == "medical_visit_term_unstated"
    assert notice.message == (
        "State EmploymentPeriod.started_on and FixedTerm.term_ends_on or "
        "planned_months: the visit hours of a fixed term depend on them; "
        "the whole annual leave bank is used"
    )
    assert (notice.status, notice.capability, notice.cause, notice.blocks) == (
        CalculationStatus.PROVISIONAL,
        "sickness",
        IssueCause.CONDITION,
        False,
    )
    (decision,) = effect.decisions
    assert decision.inputs["hours_limit"] == 18
    assert decision.rule.endswith("medical_visit_hours_limit")
