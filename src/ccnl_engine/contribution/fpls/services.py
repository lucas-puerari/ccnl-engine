"""Limitation path of the sickness and maternity ceiling of an FPLS fixed term.

INPS circ. 6/2026 par. 10.4: the sickness and maternity contributions of a
fixed-term FPLS worker fall on the daily pay up to a ceiling (120 euro in
2026); the employer pays them on the whole pay and recovers the excess
(UniEmens codes R808 and R809).  The engine charges them on the whole base:
a run whose pay may exceed the ceiling traverses :data:`MINOR_CEILING_VARIANT`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.employment.fixed_term.inputs import FixedTerm
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.period.context.services import RunContext

__all__ = ["MINOR_CEILING_VARIANT", "minor_ceiling_paths"]

#: Variant of the CCNL limitation of the ceiling not recovered.
MINOR_CEILING_VARIANT = "fpls_fixed_term_minor_ceiling"


def minor_ceiling_paths(ctx: RunContext, event_inps_base: Decimal) -> frozenset[str]:
    """Return the limitation path of a fixed term above the daily ceiling.

    A full regular month spreads its pay over the FPLS days of the month
    (:attr:`~ccnl_engine.contribution.fpls.models.FplsRules.days_per_month`);
    any other run has unknown days, so one day above the ceiling is enough.

    Returns:
        The path when the sector carries the ceiling, the contract is
        fixed-term and the pay of the run exceeds the ceiling of its days;
        else nothing.
    """
    inps = ctx.contract.year_rules.inps
    fpls = None if inps is None else inps.fpls
    ceiling = None if fpls is None else fpls.fixed_term_minor_ceiling
    if (
        fpls is None
        or ceiling is None
        or not isinstance(ctx.request.contract_type, FixedTerm)
    ):
        return frozenset()
    full_month = ctx.run_kind is RunKind.REGULAR and not ctx.proration.partial
    days = fpls.days_per_month if full_month else 1
    if ctx.monthly_gross + event_inps_base <= ceiling.daily * days:
        return frozenset()
    return frozenset({f"{ctx.contract.ccnl.meta.ccnl_id}/{MINOR_CEILING_VARIANT}"})
