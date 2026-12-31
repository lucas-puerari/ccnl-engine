"""Notices for facts that could bring a live limitation into scope."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.fact.models import PUBLIC_FACTS
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.limitation.models import HOLDING

if TYPE_CHECKING:
    from italian_payroll_engine.limitation.models import (
        LimitationFacts,
        ModelLimitation,
    )


def _missing_fields(
    limitation: ModelLimitation, facts: LimitationFacts, *, roles_stated: bool
) -> tuple[tuple[str, str], ...]:
    """Find the facts that were not stated.

    Returns:
        Pairs of scope restriction and public fact names.
    """
    scope = limitation.applies_when
    missing: list[tuple[str, str]] = []
    if scope.subsectors is not None and facts.subsector is None:
        missing.append(("subsectors", "subsector"))
    if (
        scope.roles is not None
        and not roles_stated
        and scope.roles.isdisjoint(facts.roles)
    ):
        missing.append(("roles", "roles"))
    if (
        scope.hired_by is not None
        and facts.hired_on is None
        and facts.legacy_pay_element is None
    ):
        missing.append(("hired_by", "legacy_pay_element"))
    return tuple(missing)


def _add_notice(
    issues: list[CalculationIssue], fact: str, limitation: ModelLimitation
) -> None:
    """Extend an existing request for the same fact, or add a notice."""
    for index, issue in enumerate(issues):
        if issue.fact == fact and issue.capability == limitation.capability:
            issues[index] = replace(
                issue, message=f"{issue.message} {limitation.summary}"
            )
            return
    field = PUBLIC_FACTS[fact]
    if fact == "legacy_pay_element":
        field = f"EmploymentPeriod.started_on or {field}"
    issues.append(
        CalculationIssue(
            code="limitation_scope_unknown",
            message=f"State {field}. {limitation.summary}",
            status=CalculationStatus.PROVISIONAL,
            fact=fact,
            capability=limitation.capability,
            blocks=False,
            totals=limitation.totals,
        )
    )


def with_scope_notices(
    candidates: tuple[ModelLimitation, ...],
    facts: LimitationFacts,
    issues: tuple[CalculationIssue, ...],
    *,
    roles_stated: bool,
) -> tuple[CalculationIssue, ...]:
    """Add notices for live limits that could apply if the caller supplied a fact.

    Other restrictions and the trigger still have to match. The relaxed scope
    is used only for notices, never to decide whether a limit blocks payment.

    Returns:
        The issues with notices added or existing messages extended.
    """
    result = list(issues)
    for limitation in candidates:
        if limitation.status not in HOLDING:
            continue
        missing = _missing_fields(limitation, facts, roles_stated=roles_stated)
        if not missing:
            continue
        scope = limitation.applies_when.model_copy(
            update=dict.fromkeys(k for k, _ in missing)
        )
        if limitation.model_copy(update={"applies_when": scope}).applies_to(facts):
            for _, fact in missing:
                _add_notice(result, fact, limitation)
    return tuple(result)
