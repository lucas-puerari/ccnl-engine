"""Bounds and signs of an annual project bonus limit."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.variable_pay.inputs import BonusEvent
from italian_payroll_engine.variable_pay.project.rules import (
    capped_project_events,
    project_issue,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(
    *, paid: Decimal | None, annual: Decimal | None, share: Decimal = Decimal("0.15")
) -> RunContext:
    """Set exact test inputs with an independent, caller-stated annual table.

    Returns:
        Minimal context needed for the annual cap.
    """
    rule = SimpleNamespace(share=share, provenance=SimpleNamespace(location=None))
    event = BonusEvent(date(2026, 3, 5), Decimal(801), project_pay=True)
    request = SimpleNamespace(
        events=(event,), project_paid_ytd=paid, project_annual_tabular=annual
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(parameters=SimpleNamespace(project_pay_cap=rule))
            ),
            request=request,
        ),
    )


def test_exact_remaining_bound_and_excess_notice() -> None:
    """A 15% x EUR 20,000 cap minus EUR 2,500 leaves EUR 500."""
    ctx = _ctx(paid=Decimal(2500), annual=Decimal(20000))
    events = capped_project_events(ctx)
    assert len(events) == 1
    assert isinstance(events[0], BonusEvent)
    assert events[0].amount == Decimal(500)
    issue = project_issue(ctx)
    assert issue is not None
    assert issue.code == "project_pay_above_cap"


def test_paid_beyond_limit_cannot_create_negative_pay() -> None:
    """EUR 3,001 paid already cannot cause a negative EUR 1 bonus."""
    ctx = _ctx(paid=Decimal(3001), annual=Decimal(20000))
    assert not capped_project_events(ctx)
    assert project_issue(ctx) is not None


def test_unrelated_bonus_is_untouched() -> None:
    """The per-worker limit does not bind ordinary non-project bonuses."""
    ctx = _ctx(paid=Decimal(3000), annual=Decimal(20000))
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


def test_unknown_year_paid_does_not_assume_zero() -> None:
    """Unknown prior pay does not authorize even one euro of project pay."""
    ctx = _ctx(paid=None, annual=Decimal(20000))
    assert not capped_project_events(ctx)
    issue = project_issue(ctx)
    assert issue is not None
    assert issue.fact == "project_paid_ytd"
