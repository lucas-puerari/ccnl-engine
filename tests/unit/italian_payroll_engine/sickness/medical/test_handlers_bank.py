"""The hours bank of medical visits: facts asked, excess refused."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import MedicalVisitEvent
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.medical.handlers import (
    _limit_issues,
    handle_medical_visit,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present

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


@pytest.mark.parametrize(("hours", "exceeded"), [("6", False), ("6.5", True)])
def test_hours_past_the_bank_block(hours: str, exceeded: bool) -> None:
    """12 used and a bank of 18."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(hours), used_hours=Decimal(12))

    issues = _limit_issues(event, Decimal(18), "art. 1")

    assert [(i.code, i.blocks) for i in issues] == (
        [("medical_visit_hours_exceeded", True)] if exceeded else []
    )
    assert all(i.status is CalculationStatus.INCOMPLETE for i in issues)


def _context() -> _EventHandlerCtx:
    work = present(load_ccnl("enti-ricerca-aran").work_rules)
    rules = SickPayRules(load_sick_pay_rates(), True, present(work.sickness_rules))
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

    effect = handle_medical_visit(event, _context())

    assert (effect.items, effect.intents) == ([], [])
    assert [d.reason_code for d in effect.decisions] == ["medical_visit_hourly"]
    assert effect.decisions[0].amount is None
