"""Bounds and signs of an annual project bonus limit."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from italian_payroll_engine.variable_pay.project.rules import (
    capped_project_events,
    project_issue,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(
    *,
    paid: Decimal | None,
    monthly: Decimal = Decimal("2132.25"),
    share: Decimal = Decimal("0.15"),
    ratio: int = 1,
) -> RunContext:
    """Set a table salary independent of the amount expected from the cap.

    Returns:
        Minimal context needed for the annual cap.
    """
    rule = SimpleNamespace(
        share=share, salary_fact=False, provenance=SimpleNamespace(location=None)
    )
    event = BonusEvent(date(2026, 3, 5), Decimal(801), project_pay=True)
    request = SimpleNamespace(
        events=(event,),
        project_paid_ytd=paid,
        weekly_hours=None if ratio == 1 else SimpleNamespace(value=20),
        full_time_weekly_hours=None if ratio == 1 else SimpleNamespace(value=40),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(parameters=SimpleNamespace(project_pay_cap=rule)),
                level=SimpleNamespace(
                    base_salary=SimpleNamespace(value_at=lambda day: monthly)
                ),
                tctx=SimpleNamespace(competence=date(2026, 3, 1)),
            ),
            request=request,
        ),
    )


def test_exact_remaining_bound_and_excess_notice() -> None:
    """EUR 2132.25 x 12 x 15% = EUR 3838.05; prior EUR 3338.05 leaves 500."""
    ctx = _ctx(paid=Decimal("3338.05"))
    events = capped_project_events(ctx)
    assert len(events) == 1
    assert isinstance(events[0], BonusEvent)
    assert events[0].amount == Decimal(500)
    issue = project_issue(ctx)
    assert issue is not None
    assert issue.code == "project_pay_above_cap"


def test_paid_beyond_limit_cannot_create_negative_pay() -> None:
    """EUR 3839.05 paid already cannot cause a negative EUR 1 bonus."""
    ctx = _ctx(paid=Decimal("3839.05"))
    assert not capped_project_events(ctx)
    assert project_issue(ctx) is not None


def test_unrelated_bonus_is_untouched() -> None:
    """The per-worker limit does not bind ordinary non-project bonuses."""
    ctx = _ctx(paid=Decimal("3838.05"))
    unrelated = BonusEvent(date(2026, 3, 5), Decimal(801))
    request = cast("SimpleNamespace", ctx.request)
    request.events = (unrelated,)
    assert capped_project_events(ctx) == (unrelated,)
    assert project_issue(ctx) is None
    request.events = (
        unrelated,
        BonusEvent(date(2026, 3, 5), Decimal(801), project_pay=True),
    )
    assert capped_project_events(ctx) == (unrelated,)
    request.events = (unrelated,)
    parameters = cast("SimpleNamespace", ctx.contract.ccnl.parameters)
    parameters.project_pay_cap = None
    assert capped_project_events(ctx) == (unrelated,)


def test_half_time_uses_half_of_full_time_table() -> None:
    """EUR 2132.25 x 12 x 50% x 15% = EUR 1919.03."""
    ctx = _ctx(paid=Decimal(0), ratio=2)
    events = capped_project_events(ctx)
    assert len(events) == 1  # EUR 801 remains within the half-time cap
    assert isinstance(events[0], BonusEvent)
    assert events[0].amount == Decimal(801)
    assert project_issue(ctx) is None
    ctx = _ctx(paid=Decimal("1419.03"), ratio=2)
    capped = capped_project_events(ctx)
    assert isinstance(capped[0], BonusEvent)
    assert capped[0].amount == Decimal(500)


def test_unknown_year_paid_does_not_assume_zero() -> None:
    """Unknown prior pay does not authorize even one euro of project pay."""
    ctx = _ctx(paid=None)
    assert not capped_project_events(ctx)
    issue = project_issue(ctx)
    assert issue is not None
    assert issue.fact == "project_paid_ytd"


@pytest.mark.census("dirigenza-funzioni-locali-aran")
def test_secretary_fee_cap() -> None:
    """One fifth of certified EUR 50,000 less EUR 2,500 leaves EUR 7,500."""
    ctx = _ctx(paid=Decimal(2500))
    contract = load_ccnl("dirigenza-funzioni-locali-aran")
    parameters = cast("SimpleNamespace", ctx.contract.ccnl.parameters)
    parameters.project_pay_cap = contract.parameters.project_pay_cap
    request = cast("SimpleNamespace", ctx.request)
    request.events = (BonusEvent(date(2026, 3, 5), Decimal(12000), project_pay=True),)
    request.annual_cap_salary = None
    assert not capped_project_events(ctx)
    issue = project_issue(ctx)
    assert issue is not None
    assert issue.fact == "annual_cap_salary"
    request.annual_cap_salary = Decimal(50000)
    (payable,) = capped_project_events(ctx)
    assert isinstance(payable, BonusEvent)
    assert payable.amount == Decimal(7500)


def _project(*amounts: str) -> tuple[BonusEvent, ...]:
    return tuple(
        BonusEvent(date(2026, 3, 5), Decimal(a), project_pay=True) for a in amounts
    )


def test_the_room_left_is_shared_by_the_events_in_order() -> None:
    """500 left: the first 300 are paid whole, the second only 200."""
    ctx = _ctx(paid=Decimal("3338.05"))
    cast("SimpleNamespace", ctx.request).events = _project("300", "300", "1")

    assert [e.amount for e in capped_project_events(ctx)] == [  # type: ignore[union-attr]
        Decimal(300),
        Decimal(200),
    ]


def test_project_pay_that_exactly_fills_the_room_has_no_notice() -> None:
    """500 asked against 500 left."""
    ctx = _ctx(paid=Decimal("3338.05"))
    cast("SimpleNamespace", ctx.request).events = _project("500")

    assert project_issue(ctx) is None


def test_a_missing_fact_is_an_incomplete_blocker_of_the_pay() -> None:
    """Without a sourced section the notice cites the contract."""
    issue = project_issue(_ctx(paid=None))

    assert issue is not None
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.message == "state project_paid_ytd for the annual cap (contract)"


def test_the_excess_notice_cites_the_section_of_the_clause() -> None:
    """801 asked against 500 left: 301.00 are not paid."""
    ctx = _ctx(paid=Decimal("3338.05"))
    cap = cast("SimpleNamespace", ctx.contract.ccnl.parameters).project_pay_cap
    cap.provenance = SimpleNamespace(location=SimpleNamespace(section="Art. 9"))
    issue = project_issue(ctx)

    assert issue is not None
    assert issue.capability == "base_salary"
    assert issue.message == (
        "301.00 of the proposed project pay exceeds the annual cap and is not "
        "paid (Art. 9)"
    )


def test_the_table_is_read_on_the_competence_date() -> None:
    """100 a month in March, nothing any other day: 15% of 1,200 is 180."""
    ctx = _ctx(paid=Decimal(0))
    table = {date(2026, 3, 1): Decimal(100)}
    level = cast("SimpleNamespace", ctx.contract.level)
    level.base_salary = SimpleNamespace(value_at=lambda day: table.get(day, 0))
    (payable,) = capped_project_events(ctx)

    assert isinstance(payable, BonusEvent)
    assert payable.amount == Decimal("180.00")
