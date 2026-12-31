"""Component rates for a role paid on a separate hourly minimum."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.territorial.element.rules import shared

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.hourly.rate.models import RoleMinimum
    from italian_payroll_engine.compensation.models import Allowance, Level
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def _reference_allowance(
    allowance: Allowance, rule: RoleMinimum, share: Decimal
) -> Allowance:
    """Use the component's scaling method.

    Returns:
        The reference allowance at the role's hourly rate.
    """
    if allowance.code in rule.undivided_allowances:
        return allowance
    monthly = shared(allowance.monthly, share * rule.divisor / rule.reference_divisor)
    hourly = None if allowance.hourly is None else shared(allowance.hourly, share)
    return allowance.model_copy(
        update={
            "monthly": monthly,
            "hourly": hourly,
            "provenance": rule.provenance,
        }
    )


def _role_level(
    level: Level, reference: Level, rule: RoleMinimum, share: Decimal
) -> Level:
    """Price the working level for the chosen role.

    Returns:
        The level with the selected reference components.
    """
    codes = rule.shared_allowances | rule.undivided_allowances
    own = tuple(a for a in level.fixed_allowances if a.code not in codes)
    derived = tuple(
        _reference_allowance(a, rule, share)
        for a in reference.fixed_allowances
        if a.code in codes
    )
    base = shared(reference.base_salary, share * rule.divisor / rule.reference_divisor)
    return level.model_copy(
        update={"base_salary": base, "fixed_allowances": (*own, *derived)}
    )


def with_role_minimum(
    ccnl: CCNL, request: PeriodCalculationRequest, category: WorkerCategory | None
) -> CCNL:
    """Apply the role minimum after territorial pricing.

    Returns:
        The contract with the selected rates and schedule, unchanged otherwise.
    """
    spec = ccnl.parameters.hourly_pay
    rule = None if spec is None else spec.role_minimum
    if rule is None or rule.category != category or not rule.roles & request.held_roles:
        return ccnl
    assert spec is not None
    lodging = request.service_lodging
    share = (
        rule.lodged_share
        if lodging is not None and lodging.non_resident_rooms is None
        else rule.share
    )
    code = request.level_code
    reference = ccnl.level_by_code(rule.reference_level)
    levels = tuple(
        _role_level(level, reference, rule, share) if level.code == code else level
        for level in ccnl.levels
    )
    divisor = TimeSeries(
        periods=tuple(
            p.model_copy(
                update={"value": rule.divisor, "provenance": rule.divisor_provenance}
            )
            for p in ccnl.parameters.hourly_divisor.periods
        )
    )
    hourly = spec.model_copy(
        update={
            "weekly_hours_by_level": {
                **spec.weekly_hours_by_level,
                code: rule.weekly_hours,
            },
            "holiday_hours_by_level": {
                **spec.holiday_hours_by_level,
                code: rule.holiday_hours,
            },
            "provenance": rule.provenance,
        }
    )
    return ccnl.model_copy(
        update={
            "levels": levels,
            "parameters": ccnl.parameters.model_copy(
                update={"hourly_divisor": divisor, "hourly_pay": hourly}
            ),
        }
    )
