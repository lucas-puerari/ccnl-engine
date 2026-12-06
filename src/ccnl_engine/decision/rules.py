"""Calculation decisions of the contract and tax capabilities of one run.

Each builder returns the decision a capability took in the run, or ``None``
when the capability did not run, so the capability trace can tell a
capability that decided (even a zero amount, with its reason) from one that
never executed.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from ccnl_engine.employment.category.models import parse_worker_category

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import ApprenticeshipScaling
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.variable_pay.models import PdRRules

_NONE = "none"


def _final(
    capability: str,
    reason_code: str,
    rule: tuple[str, str],
    inputs: dict[str, Decimal | str],
    amount: Decimal | None = None,
) -> CalculationDecision:
    rule_id, rule_version = rule
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL,
        reason_code=reason_code,
        rule=rule_id,
        rule_version=rule_version,
        inputs=inputs,
        amount=amount,
    )


def _ccnl_rule(ccnl: CCNL, year: int) -> tuple[str, str]:
    """Return the rule identity of a CCNL: its ruleset, or its slug and year.

    Returns:
        ``(rule, rule_version)`` of ``ccnl``.
    """
    if ccnl.ruleset is not None:
        return ccnl.ruleset.id, ccnl.ruleset.version
    return f"ccnl/{ccnl.meta.ccnl_id}", str(year)


def worker_category_decision(
    ccnl: CCNL,
    level: Level,
    declared: WorkerCategory | str | None,
    category: WorkerCategory | None,
    year: int,
) -> CalculationDecision | None:
    """Return the decision recording the worker category used in the run.

    Args:
        ccnl: The applicable CCNL.
        level: The worker's level within ``ccnl``.
        declared: Category declared on the employment, or ``None``.
        category: Category resolved for pay and contributions.
        year: Competence year, the rule version when the CCNL has no ruleset.

    Returns:
        A decision with reason ``fixed_by_level`` when the level admits a
        single category, ``declared`` when the employment gave it; ``None``
        when no category was used.
    """
    if category is None:
        return None
    declared_category = parse_worker_category(declared)
    return _final(
        "worker_category",
        "fixed_by_level" if level.category is not None else "declared",
        _ccnl_rule(ccnl, year),
        {
            "category": category.value,
            "declared": _NONE if declared_category is None else declared_category.value,
            "level": level.code,
        },
    )


def apprenticeship_scaling_decision(
    ccnl: CCNL,
    scaling: ApprenticeshipScaling | None,
    year: int,
) -> CalculationDecision | None:
    """Return the decision recording the apprenticeship percentage of the run.

    Args:
        ccnl: The applicable CCNL.
        scaling: Percentage and components of a percentage apprenticeship.
        year: Competence year, the rule version when the CCNL has no ruleset.

    Returns:
        A decision with reason ``percentage_applied``, the percentage, the
        comma-separated codes of the scaled and unscaled components and the
        reduction of a net cap when one applies;
        ``None`` when no percentage apprenticeship applies.
    """
    if scaling is None:
        return None
    return _final(
        "apprenticeship_scaling",
        "percentage_applied",
        _ccnl_rule(ccnl, year),
        {
            "percentage": scaling.percentage,
            "scaled": ",".join(scaling.scaled),
            "unscaled": ",".join(scaling.unscaled) or _NONE,
            **(
                {"net_cap_reduction": scaling.net_cap_reduction}
                if scaling.net_cap_reduction
                else {}
            ),
        },
    )


def pdr_decision(
    substitute_base: Decimal,
    eligible: Decimal,
    substitute_tax: Decimal,
    rules: PdRRules,
    year: int,
) -> CalculationDecision | None:
    """Return the decision recording the PdR substitute tax of the run.

    Args:
        substitute_base: Bonus amount routed to the PdR substitute tax.
        eligible: Part of it within the annual limit still available.
        substitute_tax: Substitute tax on ``eligible``.
        rules: PdR rules of the year.
        year: Tax year, the rule version when the rules have no ruleset.

    Returns:
        A decision with reason ``substitute_tax_applied``, or
        ``annual_limit_reached`` when nothing is left of the annual limit,
        and the substitute tax as amount; ``None`` when no bonus was routed
        to the substitute tax.
    """
    if not substitute_base:
        return None
    rule = (
        ("pdr", str(year))
        if rules.ruleset is None
        else (rules.ruleset.id, rules.ruleset.version)
    )
    return _final(
        "bonus_pdr",
        "substitute_tax_applied" if eligible else "annual_limit_reached",
        rule,
        {"eligible_amount": eligible, "ordinary_amount": substitute_base - eligible},
        substitute_tax,
    )


def contract_decisions(
    ccnl: CCNL,
    level: Level,
    declared: WorkerCategory | str | None,
    category: WorkerCategory | None,
    seniority: CalculationDecision,
    year: int,
    apprenticeship: ApprenticeshipScaling | None = None,
) -> tuple[CalculationDecision, ...]:
    """Return the worker category, seniority and apprenticeship decisions.

    Args:
        ccnl: The applicable CCNL.
        level: The worker's level within ``ccnl``.
        declared: Category declared on the employment, or ``None``.
        category: Category resolved for pay and contributions.
        seniority: The seniority decision of the run, always taken.
        year: Competence year, the rule version when the CCNL has no ruleset.
        apprenticeship: Percentage scaling of a percentage apprenticeship.

    Returns:
        The decisions of :func:`worker_category_decision`, the seniority
        and :func:`apprenticeship_scaling_decision` that were taken, in that
        order.
    """
    taken = (
        worker_category_decision(ccnl, level, declared, category, year),
        seniority,
        apprenticeship_scaling_decision(ccnl, apprenticeship, year),
    )
    return tuple(d for d in taken if d is not None)


def with_open_facts(
    decisions: tuple[CalculationDecision, ...],
    issues: tuple[CalculationIssue, ...],
) -> tuple[CalculationDecision, ...]:
    """Return ``decisions`` with those a missing fact leaves open provisional.

    A ``final`` decision of a capability a blocking issue names a missing
    fact of rests on the default of that fact: it is ``provisional``, its reason
    kept, until the caller supplies the fact.

    Returns:
        The decisions, in order.
    """
    open_facts = {i.capability for i in issues if i.fact is not None and i.blocks}
    return tuple(
        replace(d, status=CalculationStatus.PROVISIONAL)
        if d.status is CalculationStatus.FINAL and d.capability in open_facts
        else d
        for d in decisions
    )
