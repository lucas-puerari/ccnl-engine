"""The night and shift supplements of the month a holiday quota counts.

Chimica art. 12 pays Easter with "una quota giornaliera della retribuzione
globale di fatto (1/25)": on the worker-favourable reading the recurring
night and shift supplements of a turnista are part of it (maintainer
decision of 2026-12-07), so the quota of such a day
(:attr:`~.models.SundayHolidayPay.global_pay_days`) adds the supplements
the month pays for night and shift work.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.event.facade import NightShiftEvent, ShiftWorkEvent
from ccnl_engine.working_time.category.services import resolve_worked_event
from ccnl_engine.working_time.hourly.services import hourly_terms
from ccnl_engine.working_time.overtime.policies import CCNLOvertimeBands

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["month_supplements"]


def month_supplements(ctx: RunContext) -> Decimal:
    """Return the night and shift supplements the run pays.

    Returns:
        The supplement of every ``NightShiftEvent`` and ``ShiftWorkEvent``
        of the run, the caller's amount or the CCNL band's (with the band
        the CCNL adds on top); zero without such events.
    """
    events = [
        e
        for e in ctx.request.events
        if isinstance(e, (NightShiftEvent, ShiftWorkEvent))
    ]
    if not events:
        return Decimal(0)
    contract = ctx.contract
    bands = CCNLOvertimeBands.of(
        contract.ccnl, contract.tctx.competence.year, ctx.request.level_code
    )
    hourly = hourly_terms(ctx)
    paid = (resolve_worked_event(e, bands, hourly).event for e in events)
    return sum(
        (getattr(e, "supplement_amount", None) or Decimal(0) for e in paid),
        Decimal(0),
    )
