"""IVS base, solidarity and discontinuity regime of an FPLS worker."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.results import ContributionComponent
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.fpls.models import (
        FplsDiscontinuousWorkers,
        FplsRules,
    )
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.sector.models import YearRules

__all__ = ["fpls_ivs_base", "solidarity", "with_fpls_discontinuity"]

_ZERO = Decimal(0)


def fpls_ivs_base(
    base: Decimal, ivs_base: Decimal, *, ceiling_applies: bool, rules: FplsRules
) -> Decimal:
    """Return the IVS base of an FPLS worker for the period.

    A worker under the yearly massimale keeps ``ivs_base``; one enrolled by
    1995 takes the daily massimale of the band of its daily pay
    (``base`` over :attr:`FplsRules.days_per_month`), times those days.

    Returns:
        The IVS base, never above ``base``.
    """
    if ceiling_applies:
        return ivs_base
    days = Decimal(rules.days_per_month)
    daily = base / days
    band = next((b for b in reversed(rules.daily_bands) if daily > b.above), None)
    if band is None:
        return ivs_base
    return min(base, band.massimale * days)


def solidarity(
    base: Decimal, ivs_base: Decimal, rules: FplsRules
) -> tuple[ContributionComponent, ...]:
    """Return the solidarity of the pay above the IVS base.

    Returns:
        The employee and employer components on ``base - ivs_base``; none
        when nothing is above it.
    """
    excess = base - ivs_base
    if excess <= _ZERO:
        return ()
    return tuple(
        ContributionComponent(
            name=f"fpls_solidarity_{side}",
            base=excess,
            rate=rate,
            amount=money(excess * rate),
        )
        for side, rate in (
            ("employee", rules.solidarity_employee_rate),
            ("employer", rules.solidarity_employer_rate),
        )
    )


def with_fpls_discontinuity(
    year_rules: YearRules,
    workers: FplsDiscontinuousWorkers | None,
    category: WorkerCategory | None,
    subsector: str | None,
    contract_type: object,
) -> YearRules:
    """Return ``year_rules`` of a fixed term in the IDIS regime.

    The IDIS joins every employer rate outside the IVS, so it falls on the
    whole INPS base like the other minor contributions; the additional
    NASpI takes the reduced rate and its record.

    Returns:
        ``year_rules`` unchanged unless the contract is fixed-term, the CCNL
        names the admitted ``workers``, the worker is one of them and the
        sector rules carry the regime; otherwise a copy with the regime.
    """
    inps = year_rules.inps
    fpls = None if inps is None else inps.fpls
    regime = None if fpls is None else fpls.discontinuity
    if (
        inps is None
        or regime is None
        or workers is None
        or not isinstance(contract_type, FixedTerm)
        or not workers.admits(category, subsector)
    ):
        return year_rules
    idis = regime.employer_rate
    rates = inps.model_copy(
        update={
            "employer_rate": inps.employer_rate + idis,
            "employer_rate_by_category": {
                c: r + idis for c, r in inps.employer_rate_by_category.items()
            },
            "employer_fixed_term_rate_by_category": {
                c: r + idis
                for c, r in inps.employer_fixed_term_rate_by_category.items()
            },
        }
    )
    return year_rules.model_copy(
        update={
            "inps": rates,
            "fixed_term_additional_rate": regime.fixed_term_additional_rate,
            "fixed_term_additional_rate_provenance": regime.provenance,
        }
    )
