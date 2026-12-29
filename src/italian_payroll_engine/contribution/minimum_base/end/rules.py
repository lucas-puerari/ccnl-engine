"""The pay of a run that is not the pay of its month, for the INPS minimum.

The minimum is counted on the days paid of the month.  The ratei of the extra
months, the leave left and the indemnities of the end of the employment pay
no day of it: they are contributed on top, as an extra month paid by a run of
its own is.  No source says it for every employee; INPS circ. 196/1995, for
the Fondo Volo only, counts an extra month toward the minimum.  Ferie taken in
excess and withheld at the end are set against that pay first; what is left of
them lowers the pay the minimum is compared with.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Protocol

from italian_payroll_engine.pay_item.services import _ZERO

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["with_end_pay"]


class _Payment(Protocol):
    def added_to(self, totals: _EventTotals) -> _EventTotals: ...


def with_end_pay(
    ctx: RunContext,
    totals: _EventTotals,
    ratei: tuple[_Payment, ...],
    leave: tuple[_Payment, ...],
) -> _EventTotals:
    """Return ``totals`` with the INPS base of the pay beside the month.

    Args:
        ctx: Context of the run.
        totals: Totals of the events of the run.
        ratei: The ratei of the extra months the run pays, and what an
            insurer has paid of them.
        leave: The same for the leave.

    Returns:
        The totals; ``end_inps_base`` is the INPS base of ``ratei`` on a run
        that pays any, and with it that of ``leave`` and of the events taxed
        apart (the notice) on the run that closes the employment, zero when
        more is withheld than paid.
    """
    closes = ctx.closes_employment
    after = totals
    for payment in (ratei if ctx.settlements else ()) + (leave if closes else ()):
        after = payment.added_to(after)
    paid = after.inps_base - totals.inps_base
    if closes:
        paid += totals.apart_inps_base
    return replace(totals, end_inps_base=max(paid, _ZERO))
