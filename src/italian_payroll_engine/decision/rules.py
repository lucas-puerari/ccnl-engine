"""Calculation decisions of the contract and tax capabilities of one run.

Each builder returns the decision a capability took in the run, or ``None``
when the capability did not run, so the capability trace can tell a
capability that decided (even a zero amount, with its reason) from one that
never executed.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.completion.rules import completed_contract
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.category.models import parse_worker_category
from italian_payroll_engine.employment.inputs import Apprentice

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import ApprenticeshipScaling
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.variable_pay.models import PdRRules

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
        substitute_base: Bonus routed to the PdR substitute tax, net of its
            employee INPS.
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
    contract_type: Apprentice | None = None,
    competence: date | None = None,
    hired_on: date | None = None,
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
        contract_type: Apprentice contract, when one was declared.
        competence: First day of the competence month.
        hired_on: Start date of the employment or apprenticeship.

    Returns:
        The decisions of :func:`worker_category_decision`, the seniority
        and :func:`apprenticeship_scaling_decision` that were taken, in that
        order.
    """
    taken = (
        worker_category_decision(ccnl, level, declared, category, year),
        seniority,
        apprenticeship_scaling_decision(ccnl, apprenticeship, year),
        (
            _final(
                "base_salary",
                "training_completed_qualified_level",
                _ccnl_rule(ccnl, year),
                {
                    "destination_level": level.code,
                    "training_ends_on": (
                        str(contract_type.training_ends_on)
                        if contract_type is not None and contract_type.training_ends_on
                        else "derived_from_suspensions"
                    ),
                },
            )
            if contract_type is not None
            and competence is not None
            and not isinstance(
                completed_contract(ccnl, level, contract_type, competence, hired_on),
                type(contract_type),
            )
            else None
        ),
    )
    return tuple(d for d in taken if d is not None)


def contract_decisions_for_run(
    ctx: RunContext, seniority: CalculationDecision
) -> tuple[CalculationDecision, ...]:
    """Record the contract decisions from the run's employment facts.

    Returns:
        The decisions taken for the run's contract.
    """
    request, contract = ctx.request, ctx.contract
    original = ctx.completed_apprentice or request.contract_type
    return contract_decisions(
        contract.ccnl,
        contract.level,
        request.category,
        ctx.worker_category,
        seniority,
        contract.tctx.competence.year,
        ctx.apprenticeship,
        contract_type=(original if isinstance(original, Apprentice) else None),
        competence=contract.tctx.competence,
        hired_on=(
            request.employment_period.started_on if request.employment_period else None
        ),
    )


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
