"""The renewal increment a run taxes at 5%, once its absences are posted."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.renewal_minimum.borne.rules import (
    borne_increment,
    top_up,
    topped_up_increment,
)
from italian_payroll_engine.compensation.renewal_minimum.services import (
    assess_run,
    regular_increment,
    renewal_minimum,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.renewal_minimum.rules import (
        RenewalMinimumAssessment,
    )
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["assessed", "borne_by_employer"]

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


def _pay(chain: MonthlyPayChain) -> Decimal:
    return chain.base + chain.seniority + chain.absence_total


def assessed(
    ctx: RunContext, items: tuple[PayItem, ...]
) -> RenewalMinimumAssessment | None:
    """Return the renewal regime on the minimo and the top-ups of the run.

    Returns:
        The assessment of the context; one of its own for a worker paid by
        the hour who has a top-up and no hour worked, and so no minimo.
    """
    held = renewal_minimum(ctx)
    if held is not None or ctx.proration.hourly is None or not top_up(items):
        return held
    return assess_run(ctx, topped_up=True)


def borne_by_employer(
    ctx: RunContext,
    assessment: RenewalMinimumAssessment,
    items: tuple[PayItem, ...],
) -> Decimal:
    """Return the renewal increment inside the pay the employer bears.

    The assessment of the context stays on the whole month: the slots still
    to come are projected on it, absences or not.

    Args:
        ctx: The run.
        assessment: The assessment of its minimo.
        items: The pay items of the run.

    Returns:
        The increment to tax, zero when the regime taxes none.
    """
    whole = assessment.taxed_increment
    if whole is None:
        return _ZERO
    counted = tuple(item for item in items if _reduces(ctx, item))
    pay = _pay(ctx.chain)
    if ctx.proration.hourly is None:
        return borne_increment(whole, pay, counted)
    month = _pay(ctx.regular_chain)
    return topped_up_increment(whole, counted, pay, regular_increment(ctx), month)
