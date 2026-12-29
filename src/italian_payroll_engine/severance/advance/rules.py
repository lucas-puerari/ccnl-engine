"""The TFR paid in advance in the year of a run."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent
from italian_payroll_engine.severance.provision.models import TfrAdvancePaid

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["advances_before", "advances_of_run", "advances_of_year", "total"]


def total(advances: Iterable[TfrAdvancePaid]) -> Decimal:
    """Return the sum of ``advances``.

    Returns:
        The sum of their amounts, zero without.
    """
    return sum((a.amount for a in advances), Decimal(0))


def advances_before(ctx: RunContext) -> tuple[TfrAdvancePaid, ...]:
    """Return the advances the earlier runs paid in the year of the run.

    Only the year of the run counts: the fund the caller states at 31
    December of the year before is already net of the earlier advances.  An
    advance the state records counts even in a year whose quotas are not
    known in full (balances imported without them).

    Returns:
        The advances the opening state records, in day order.
    """
    year = ctx.cp.year
    quotas = ctx.opening.accrual.tfr_quotas
    return next((q.advances for q in quotas if q.year == year), ())


def advances_of_run(ctx: RunContext) -> tuple[TfrAdvancePaid, ...]:
    """Return the advances a ``TfrAdvanceEvent`` of the run states.

    The quota of the month (no ``amount``) is left out: it is of the year and
    takes nothing off the fund the revaluation counts.

    Returns:
        One per event, in the order of the events.
    """
    return tuple(
        TfrAdvancePaid(e.event_date, e.amount)
        for e in ctx.request.events
        if isinstance(e, TfrAdvanceEvent) and e.amount is not None
    )


def advances_of_year(ctx: RunContext) -> tuple[TfrAdvancePaid, ...]:
    """Return the advances of the year of the run, those it states included.

    Returns:
        :func:`advances_before` and :func:`advances_of_run`, in day order.
    """
    paid = (*advances_before(ctx), *advances_of_run(ctx))
    return tuple(sorted(paid, key=lambda a: a.paid_on))
