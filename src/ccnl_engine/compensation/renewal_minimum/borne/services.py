"""The renewal increment a run taxes at 5%, once its absences are posted."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.renewal_minimum.borne.rules import (
    borne_increment,
    with_taxed,
)
from ccnl_engine.compensation.renewal_minimum.services import renewal_settlement
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.compensation.renewal_minimum.rules import (
        RenewalMinimumAssessment,
    )
    from ccnl_engine.extra_month.settlement.services import ExtraMonthSettlement
    from ccnl_engine.pay_item.facade import PayItem
    from ccnl_engine.period.context.services import RunContext

__all__ = ["settled_renewal"]

_ZERO = Decimal(0)
_EXTRA = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})
#: Prefixes of the items an insurer already paid, withheld by a later run.
_RATEI, _FERIE = "insurer_ratei_", "insurer_ferie_"


def _reduces(ctx: RunContext, item: PayItem) -> bool:
    """Return whether ``item`` counts on the pay that holds the increment.

    The ratei an insurer paid are those of an extra month: the run of a month
    withholds them from ratei it pays apart from its minimo.  The ferie it
    paid are days of the month, but at the end of the employment they come
    off the ferie paid out.

    Returns:
        ``True`` for every other item.
    """
    if item.item_id.startswith(_RATEI):
        return ctx.run_kind in _EXTRA
    if item.item_id.startswith(_FERIE):
        return not ctx.closes_employment
    return True


def settled_renewal(
    ctx: RunContext,
    assessment: RenewalMinimumAssessment,
    items: tuple[PayItem, ...],
    taxable: Decimal,
) -> ExtraMonthSettlement:
    """Take the renewal increment the employer bears out of the ordinary base.

    The assessment of the context stays on the whole month: the slots still
    to come are projected on it, absences or not.

    Args:
        ctx: The run.
        assessment: The assessment of its minimo, with an increment to tax.
        items: The pay items of the run.
        taxable: Its ordinary taxable with the increment still inside.

    Returns:
        The settlement of the increment inside the employer pay, never above
        ``taxable``.
    """
    chain = ctx.chain
    taxed = borne_increment(
        assessment.taxed_increment or _ZERO,
        chain.base + chain.seniority + chain.absence_total,
        tuple(item for item in items if _reduces(ctx, item)),
    )
    taxed = min(taxed, max(taxable, _ZERO))
    return renewal_settlement(
        ctx, with_taxed(assessment, taxed, ctx.var_pay_rules.rinnovo)
    )
