"""The TFR base of a run left without the pay of a rest extension.

Turismo art. 114 bis c. 5 counts the extension "ai soli fini del calcolo
dei ratei di ferie, tredicesima e quattordicesima mensilità, con esclusione
del trattamento di fine rapporto": the run pays the days of the extension
and the ratei they add, which stay in the INPS and IRPEF bases (the CCNL
sets the TFR base only, art. 2120 c. 2 c.c.), but leaves out of the TFR
base the ordinary pay of the extension days and the share of the 13th, the
14th and the ferie settled on them.  The ferie of the extension are valued
on the CCNL's default yearly days (the lower count, which keeps more pay in
the TFR).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.rest_extension.ratei.rules import (
    extension_credit,
    extension_term,
    month_working,
)
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.event.total.handlers import _EventTotals
    from ccnl_engine.ledger.models import LedgerEntry
    from ccnl_engine.pay_item.facade import PayItem
    from ccnl_engine.period.context.services import RunContext

__all__ = ["RateiOnlyExclusion", "ratei_only_exclusion"]

_ZERO = Decimal(0)
_TWELVE = Decimal(12)
_FERIE = "leave_ferie_"


@dataclass(frozen=True)
class RateiOnlyExclusion:
    """The pay of the extension the TFR base of the run leaves out.

    Attributes:
        tfr_excluded: Amount taken off the TFR base.
        items: None: the exclusion pays nothing.
        entries: None.
    """

    tfr_excluded: Decimal = _ZERO
    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` with the TFR base less the excluded pay.

        Returns:
            A copy of ``totals``.
        """
        return replace(totals, tfr_base=totals.tfr_base - self.tfr_excluded)


def _ferie_days(ctx: RunContext, credit: Decimal) -> Decimal:
    rules = ctx.contract.ccnl.work_rules
    leave = None if rules is None else rules.leave_rules
    return _ZERO if leave is None else leave.default_annual_days * credit / _TWELVE


def ratei_only_exclusion(
    ctx: RunContext, items: tuple[PayItem, ...]
) -> RateiOnlyExclusion:
    """Return the pay of the extension the run keeps out of the TFR base.

    ``items`` are the extra-month and leave settlements of the run.

    Returns:
        Nothing to exclude unless the run's contract is extended for the
        ratei alone; else the ordinary pay of the extension days of the
        month, and the share of the settled 13th, 14th and ferie the
        extension added.
    """
    request = ctx.request
    contract, period = request.contract_type, request.employment_period
    term = extension_term(ctx.contract.ccnl, contract, period)
    if term is None or period is None:
        return RateiOnlyExclusion()
    month = ctx.contract.tctx.competence
    full, to_term = month_working(month.year, month.month, term, period)
    excluded = money(ctx.tfr_pay * (full - to_term) / full) if full else _ZERO
    credit = extension_credit(term, period)
    for item in items:
        if item.kind == "extra_month_earning" and item.quantity:
            months = item.quantity * _TWELVE
            excluded += money(item.amount * min(credit, months) / months)
        elif item.item_id.startswith(_FERIE) and item.quantity:
            days = min(item.quantity, _ferie_days(ctx, credit))
            excluded += money(item.amount * days / item.quantity)
    return RateiOnlyExclusion(tfr_excluded=excluded)
