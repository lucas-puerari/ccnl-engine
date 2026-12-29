"""Resolve an unstated employer material from the classification level."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.services import resolve_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def employer_with_level_material(
    employer: EmployerProfile, level_code: str, ccnl: CCNL
) -> tuple[EmployerProfile, bool]:
    """Infer an unstated material from the contract's classification.

    Returns:
        The employer and whether its material was inferred.
    """
    if employer.subsector is not None:
        return employer, False
    level = next((lv for lv in ccnl.levels if lv.code == level_code), None)
    if level is None or level.default_subsector is None:
        return employer, False
    return replace(employer, subsector=level.default_subsector), True


def with_level_material(
    request: PeriodCalculationRequest, repo: KnowledgeRepository
) -> tuple[PeriodCalculationRequest, bool]:
    """Supply the material of a level only when the employer leaves it blank.

    Returns:
        The request and whether the sub-sector was supplied by its level.
    """
    if request.employer.subsector is not None:
        return request, False
    employer, defaulted = employer_with_level_material(
        request.employer, request.level_code, resolve_ccnl(repo, request.ccnl_id)
    )
    return replace(request, employer=employer) if defaulted else request, defaulted
