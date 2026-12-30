"""Statutory coverage and net basis of the nurses' overtime regime."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from italian_payroll_engine.pay_item.rounding.policies import contribution_base, money

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.compensation.models import CCNLParameters
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.regime.models import PreferentialTaxRegime
    from italian_payroll_engine.regime.requirement.rules import RegimeFacts

NURSE_OVERTIME = "nurse_overtime"
type NurseOvertimeCoverage = Literal["ssn", "accredited_private"]


def nurse_regime(
    parameters: CCNLParameters,
    regimes: Mapping[NurseOvertimeCoverage, PreferentialTaxRegime],
    request: PeriodCalculationRequest,
    facts: RegimeFacts,
) -> tuple[PreferentialTaxRegime | None, RegimeFacts]:
    """Select the statutory rule and resolve its one eligibility fact.

    Returns:
        The applicable regime, if configured, and the worker facts for assessment.
    """
    coverage = parameters.nurse_overtime
    regime = regimes.get(coverage) if coverage is not None else None
    if regime is None:
        return None, facts
    if coverage == "ssn":
        declaration: bool | None = "infermiere" in request.held_roles
    else:
        declaration = request.private_nurse_overtime
        levels = parameters.nurse_overtime_levels
        if declaration is None and levels and request.level_code not in levels:
            declaration = False
    return regime, replace(facts, nurse_overtime=declaration)


def nurse_contribution_rate(
    overtime: Decimal, base: Decimal, contributions: Decimal, *, whole_euro: bool
) -> Decimal:
    """Allocate actual worker contributions proportionally, as for PdR.

    Returns:
        The effective contribution rate on the eligible overtime. Overtime
        alone takes the whole contribution, including rounding residuals.
    """
    denominator = (
        base
        if overtime == base
        else contribution_base(
            base,
            whole_euro=whole_euro,
        )
    )
    return min(Decimal(1), contributions / (denominator or overtime))


@dataclass(frozen=True, slots=True)
class NurseOvertimeBasis:
    """Applied worker contribution rate and gross already assessed in this run."""

    rate: Decimal | None = None
    before: Decimal = Decimal(0)

    def net(self, gross: Decimal) -> Decimal:
        """Allocate worker contributions to overtime.

        Returns:
            The cumulative net, leaving rounding residuals on ordinary pay.
        """
        return gross - money(gross * (self.rate or Decimal(0)))
