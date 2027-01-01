"""The notice of a trasferta priced without the roles of the worker."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.subsector.validators import (
    travel_role_issue,
)
from italian_payroll_engine.events import TravelAllowanceEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(
    roles: frozenset[str] | None,
    daily: Decimal | None = None,
    ccnl: str = "commercio-confcommercio",
) -> RunContext:
    """Return the facts of a run with one trasferta of 14 hours.

    Returns:
        A stand-in for the run of a worker of ``ccnl``.
    """
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(14),
        daily_amount=daily,
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(events=(trip,), roles=roles),
            contract=SimpleNamespace(ccnl=load_ccnl(ccnl)),
        ),
    )


def test_unstated_roles_are_a_notice_that_does_not_block() -> None:
    """Commercio pays the drivers apart: the general rule, and a notice."""
    issue = travel_role_issue(_ctx(None))

    assert issue is not None
    assert (issue.code, issue.capability, issue.fact) == (
        "travel_role_default",
        "travel_allowance",
        "roles",
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert not issue.blocks
    assert issue.blocks is False
    assert "(trasporto_merci, trasporto_mobili)" in issue.message


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(frozenset()),
        _ctx(None, daily=Decimal(50)),
        _ctx(None, ccnl="turismo-federalberghi"),
    ],
    ids=["no role", "a stated amount", "one diaria for all"],
)
def test_no_notice_when_the_roles_cannot_change_the_diaria(ctx: RunContext) -> None:
    """Roles stated, an amount of the caller, or no diaria by role."""
    assert travel_role_issue(ctx) is None
