"""Select mandatory role-specific classification passages before pricing a month."""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.entry.step.rules import months_later
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.entry.models import RoleTransition
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def _credited_level(
    level: Level,
    worker: PeriodCalculationRequest | Employment,
    day: date,
    matches: list[RoleTransition],
) -> Level:
    """Select the highest passage earned on certified qualifying service.

    Returns:
        The level with a mandatory cutoff for the chosen passage, if earned.

    Raises:
        InvalidInputError: When the qualification or credited service is unknown.
    """
    if isinstance(worker.contract_type, Apprentice):
        return level
    if len({r.role for r in matches}) != 1:
        msg = "multiple career passages use the same certified service count"
        raise InvalidInputError(msg, field="Employment.roles", feature="base_salary")
    previous_month = day.replace(day=1) - timedelta(days=1)
    service = worker.seniority
    months = None if service is None else service.career_months_at(previous_month)
    if months is None:
        msg = "the role passage needs qualifying career months in the employer records"
        raise InvalidInputError(
            msg, field="Employment.seniority.career_months", feature="base_salary"
        )
    chosen = max(
        (step for step in matches if step.after_months <= months),
        key=lambda step: step.after_months,
        default=None,
    )
    if chosen is None:
        return level
    assert service is not None
    assert service.career_months is not None
    maturity = months_later(service.as_of, chosen.after_months - service.career_months)
    effective = max(chosen.from_day, months_later(maturity.replace(day=1), 1))
    return level.model_copy(
        update={"transition_to": chosen.to, "transition_by": effective}
    )


def _level_with_role_transition(
    level: Level, worker: PeriodCalculationRequest | Employment, day: date
) -> Level:
    """Select one applicable mandatory transition for a level.

    Returns:
        The level with its applicable passage, or the unchanged level.

    Raises:
        InvalidInputError: When roles conflict or the level start is missing.
    """
    matches = [
        rule
        for rule in level.role_transitions
        if rule.role in (worker.roles or ())
        and day >= rule.from_day
        and (rule.until_day is None or day <= rule.until_day)
    ]
    if not matches or level.code != worker.level_code:
        return level
    if all(rule.credited_service for rule in matches):
        return _credited_level(level, worker, day, matches)
    if len(matches) > 1:
        msg = "multiple mandatory role passages apply"
        raise InvalidInputError(msg, field="Employment.roles", feature="base_salary")
    rule = matches[0]
    if rule.after_months and worker.level_started_on is None:
        msg = "the mandatory role passage needs the date the level began"
        raise InvalidInputError(
            msg, field="Employment.level_started_on", feature="base_salary"
        )
    return level.model_copy(
        update={
            "transition_to": rule.to,
            "transition_after_months": rule.after_months or None,
            "transition_by": rule.from_day if not rule.after_months else None,
        }
    )


def with_role_transitions(
    ccnl: CCNL, worker: PeriodCalculationRequest | Employment, day: date
) -> CCNL:
    """Activate only passages whose role is stated and cutoff has arrived.

    Returns:
        The agreement with applicable mandatory level steps selected.
    """
    if not any(level.role_transitions for level in ccnl.levels):
        return ccnl
    changed = [_level_with_role_transition(level, worker, day) for level in ccnl.levels]
    return ccnl.model_copy(update={"levels": tuple(changed)})
