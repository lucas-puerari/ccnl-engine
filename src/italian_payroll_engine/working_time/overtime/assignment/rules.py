"""Overtime absorbed by a qualifying fixed-plus-variable assignment award."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.types import OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.inputs import OvertimeEvent


class AssignmentAbsorption(BaseModel):
    """Strict annual award threshold for an identified assignment and pay element."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    level: str
    role: str
    valid_from: date
    fixed_annual: Decimal = Field(ge=0)
    variable_code: str
    payments: int = Field(ge=1)
    annual_threshold: Decimal = Field(gt=0)
    kinds: frozenset[OvertimeKind]
    provenance: RuleProvenance


def assignment_absorption(
    event: OvertimeEvent, terms: HourlyTerms
) -> tuple[HourlyTerms, CalculationDecision | None]:
    """Use the declared award for the threshold, not as ordinary hourly pay.

    Returns:
        The hourly terms and a zero-amount decision above the threshold, or
        no decision when ordinary overtime still applies. An explicit multiplier
        remains available for certified exceptions.
    """
    supplements = terms.supplements
    rule = None if supplements is None else supplements.overtime_assignment_absorption
    chain = terms.chain
    if rule is None or chain is None:
        return terms, None
    if (
        event.kind not in rule.kinds
        or event.event_date < rule.valid_from
        or terms.level_code != rule.level
        or rule.role not in (terms.roles or ())
    ):
        return terms, None
    selected = tuple(
        (a, v) for a, v in chain.allowances if a.code != rule.variable_code
    )
    variable = sum(
        (v for a, v in chain.allowances if a.code == rule.variable_code), Decimal(0)
    )
    hourly = replace(terms, chain=replace(chain, allowances=selected))
    award = rule.fixed_annual + variable * rule.payments
    if event.multiplier is not None or award <= rule.annual_threshold:
        return hourly, None
    return hourly, CalculationDecision(
        capability="overtime",
        status=CalculationStatus.FINAL,
        reason_code="overtime_absorbed_by_assignment",
        rule=terms.rule_of(
            "work_rules.time_supplements.overtime_assignment_absorption"
        ),
        rule_version=terms.version,
        inputs={
            "annual_award": award,
            "threshold": rule.annual_threshold,
            "hours": event.hours,
        },
        amount=Decimal(0),
        source=rule.provenance.location,
    )
