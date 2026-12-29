"""The INPS indemnity table a run reads and the rules it cites."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import DataIntegrityError

if TYPE_CHECKING:
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.base.models import RegimeDailyBase
    from italian_payroll_engine.sickness.indemnity.models import InpsSickPayRates

__all__ = ["daily_base", "fixed_term_rule", "inps_cover", "inps_rates", "inps_rule"]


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


def inps_cover(
    ctx: RunContext, rates: InpsSickPayRates, category: WorkerCategory | None
) -> bool | None:
    """Return whether INPS pays the sickness indemnity to the worker.

    Returns:
        ``False`` for a group of workers that owes no sickness contribution
        (:mod:`~italian_payroll_engine.contribution.insured_group.models`), whatever the
        category; else, and for an apprentice, who pays the contribution of
        the law (L. 296/2006 art. 1 c. 773), what the coverage of the table
        says.
    """
    inps = ctx.contract.year_rules.inps
    group = None if inps is None else inps.insured_group
    contract = ctx.request.contract_type
    if (
        group is not None
        and not group.sickness_insured
        and not isinstance(contract, Apprentice)
    ):
        return False
    meta = ctx.contract.ccnl.meta
    return rates.covers(
        str(meta.tax_sector),
        None if category is None else str(category),
        contract.type,
        meta.ccnl_id,
    )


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
