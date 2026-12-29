"""INPS rules a run reads besides the rates of its sector."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employment.inputs import Apprentice

if TYPE_CHECKING:
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["insured_group_rules", "sick_pay_supplement_rules"]


def insured_group_rules(ctx: RunContext, inps_name: str) -> tuple[Rule, ...]:
    """Return the INPS group of the worker, with the clause that places it.

    Returns:
        ``<inps>:inps.insured_groups[<group>]`` and the levels of the CCNL;
        empty for a worker of no group and for an apprentice, whose rates are
        those of the law.
    """
    meta = ctx.contract.ccnl.meta
    group = meta.insured_group(ctx.contract.level.code)
    inps = ctx.contract.year_rules.inps
    if (
        group is None
        or inps is None
        or inps.insured_group is None
        or meta.insured_groups is None
        or isinstance(ctx.request.contract_type, Apprentice)
    ):
        return ()
    return (
        (f"{inps_name}:inps.insured_groups[{group}]", inps.insured_group.provenance),
        (f"ccnl/{meta.ccnl_id}:meta.insured_groups", meta.insured_groups.provenance),
    )


def sick_pay_supplement_rules(ctx: RunContext, inps_name: str) -> tuple[Rule, ...]:
    """Return the additional sickness contribution of the regime of the CCNL.

    Returns:
        ``<inps>:inps.sick_pay_supplements[<regime>]`` with its record; empty
        when the CCNL names no regime or the year has no ordinary rates.
    """
    work = ctx.contract.ccnl.work_rules
    sickness = None if work is None else work.sickness_rules
    regime = None if sickness is None else sickness.inps_regime
    inps = ctx.contract.year_rules.inps
    named = next(
        (r for r in ctx.repo.load_sick_pay_rates().regimes if r.id == regime), None
    )
    if (
        regime is None
        or inps is None
        or not (named is None or named.additional_contribution)
    ):
        return ()
    supplement = inps.sick_pay_supplements.get(regime)
    record = None if supplement is None else supplement.provenance
    return ((f"{inps_name}:inps.sick_pay_supplements[{regime}]", record),)
