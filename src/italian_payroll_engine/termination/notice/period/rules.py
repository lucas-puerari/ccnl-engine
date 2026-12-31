"""The facts of the employment period the notice is read with."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from italian_payroll_engine.employment.period.causes.types import NaspiCase

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["period_terms"]

_TERMS = (
    "ended_on",
    "ended_by",
    "just_cause",
    "probation_until",
    "hired_on",
    "ground",
    "disciplinary",
    "training_hours",
    "protected_parent",
)


def period_terms(period: EmploymentPeriod | None) -> dict[str, Any]:
    """Return the terms the employment period states, ``None`` without it.

    Returns:
        The end, its cause, just cause, ground, probation, hire and training.
    """
    if period is None:
        return {**dict.fromkeys(_TERMS), "protected_parent": False}
    return {
        "ended_on": period.ended_on,
        "ended_by": period.ended_by,
        "just_cause": period.just_cause,
        "probation_until": period.probation_until,
        "hired_on": period.started_on,
        "ground": period.dismissal_ground,
        "disciplinary": period.disciplinary_dismissal,
        "training_hours": period.training_hours,
        "protected_parent": period.naspi_case is NaspiCase.PROTECTED_MATERNITY,
    }
