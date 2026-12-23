"""The INPS indemnity table a run reads and the rules it cites."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.employment.fixed_term.inputs import FixedTerm
from ccnl_engine.errors import DataIntegrityError

if TYPE_CHECKING:
    from ccnl_engine.capability.rule.services import Rule
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.sickness.base.models import RegimeDailyBase
    from ccnl_engine.sickness.indemnity.models import InpsSickPayRates

__all__ = ["daily_base", "fixed_term_rule", "inps_rates", "inps_rule"]


def daily_base(ctx: RunContext, regime: str | None) -> RegimeDailyBase | None:
    """Return the daily base of the INPS regime the CCNL names.

    Returns:
        The base of the regime, ``None`` for the general one.
    """
    rates = ctx.repo.load_sick_pay_rates()
    found = next((r for r in rates.regimes if r.id == regime), None)
    return None if found is None else found.daily_base


def inps_rates(ctx: RunContext, regime: str | None) -> InpsSickPayRates:
    """Return the INPS indemnity table of the regime the CCNL names.

    Returns:
        The bundled table, with the bands of ``regime`` when one is named.

    Raises:
        DataIntegrityError: When the bundled table has no such regime.
    """
    try:
        return ctx.repo.load_sick_pay_rates().for_regime(regime)
    except KeyError:
        msg = (
            f"ccnl/{ctx.contract.ccnl.meta.ccnl_id}: "
            f"work_rules.sickness_rules.inps_regime {regime!r} is not a "
            "regime of the INPS sick-pay rates"
        )
        raise DataIntegrityError(msg) from None


def fixed_term_rule(ctx: RunContext) -> tuple[Rule, ...]:
    """Return the D.L. 463/1983 art. 5 rule of a fixed-term contract.

    Returns:
        ``inps/sick-pay-rates:fixed_term`` for a fixed-term contract, with
        ``:seasonal`` for a seasonal one; else nothing.
    """
    contract = ctx.request.contract_type
    if not isinstance(contract, FixedTerm):
        return ()
    rates = inps_rates(ctx, None)
    limit = rates.fixed_term
    return (
        (
            "inps/sick-pay-rates:fixed_term",
            None if limit is None else limit.provenance,
        ),
        *(
            (("inps/sick-pay-rates:seasonal", rates.seasonal),)
            if contract.seasonal_or_peak
            else ()
        ),
    )


def inps_rule(ctx: RunContext, regime: str | None) -> Rule:
    """Return the INPS indemnity bands a sick day reads, with their provenance.

    Returns:
        ``inps/sick-pay-rates:bands``, or ``:regimes[<id>]`` for a regime.
    """
    name = "bands" if regime is None else f"regimes[{regime}]"
    return (
        f"inps/sick-pay-rates:{name}",
        inps_rates(ctx, regime).bands_provenance,
    )
