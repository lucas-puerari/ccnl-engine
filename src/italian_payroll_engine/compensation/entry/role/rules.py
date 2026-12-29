"""Select mandatory role-specific classification passages before pricing a month."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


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
    if len(matches) > 1:
        msg = "multiple mandatory role passages apply"
        raise InvalidInputError(msg, field="Employment.roles", feature="base_salary")
    if not matches or level.code != worker.level_code:
        return level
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
