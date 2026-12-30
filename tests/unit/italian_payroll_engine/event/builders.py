"""Shared opening context for direct event allocation tests."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.event.handlers import _EventHandlerCtx

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.event.handlers import FringeThreshold
    from italian_payroll_engine.pay_item.facade import CompetencePeriod
    from italian_payroll_engine.pay_item.policies import PolicyContext, PolicyResolver


def event_context(
    cp: CompetencePeriod,
    payment_date: date,
    resolver: PolicyResolver,
    context: PolicyContext,
    threshold: FringeThreshold,
) -> _EventHandlerCtx:
    """Build the opening context for events with no prior fringe pay.

    Returns:
        The handler context with neutral opening balances and terms.
    """
    return _EventHandlerCtx(
        evt_id="",
        cp=cp,
        payment_date=payment_date,
        resolver=resolver,
        context=context,
        fringe_threshold=threshold,
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
    )
