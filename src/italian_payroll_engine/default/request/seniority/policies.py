"""Defaults of the services a seniority counts apart."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["SENIORITY_DEFAULTS"]

_PENDING = FactEnforcement.PENDING
_REPORTED = FactEnforcement.REPORTED

SENIORITY_DEFAULTS: Mapping[str, FieldDefault] = {
    "SeniorityFact.step_months_adjustment": requires_fact(
        "seniority",
        "seniority.step_months_adjustment",
        _REPORTED,
        "a step conditional on assessment is paid as eligible with a "
        "non-blocking notice; zero confirms an assessment without delay",
    ),
    "SeniorityFact.career_months": requires_fact(
        "base_salary",
        "seniority.career_months",
        _PENDING,
        "the service months stand for the career of a career-gated allowance "
        "or loyalty award; a declared mandatory career passage instead requires "
        "its certified qualifying months",
    ),
    "SeniorityFact.operaio_months": absence_is_fact(
        "no service as an operaio before the passage to impiegato; a CCNL whose "
        "ferie count it in part says so in a notice"
    ),
    "SeniorityFact.apprenticeship_months": requires_fact(
        "seniority",
        "seniority.apprenticeship_months",
        _REPORTED,
        "unknown past apprenticeship duration: a CCNL that credits a share "
        "towards increments shows the service alone, a lower bound, with a "
        "notice naming apprenticeship_months that does not block; zero "
        "confirms no preceding apprenticeship",
    ),
}
