"""Resolve an unstated employer material from the classification level."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.catalog.services import resolve_ccnl

if TYPE_CHECKING:
    from ccnl_engine.period.ports import KnowledgeRepository
    from ccnl_engine.period.requests import PeriodCalculationRequest


def with_level_material(
    request: PeriodCalculationRequest, repo: KnowledgeRepository
) -> tuple[PeriodCalculationRequest, bool]:
    """Supply the material of a level only when the employer leaves it blank.

    Returns:
        The request and whether the sub-sector was supplied by its level.
    """
    if request.employer.subsector is not None:
        return request, False
    ccnl = resolve_ccnl(repo, request.ccnl_id)
    level = next((lv for lv in ccnl.levels if lv.code == request.level_code), None)
    if level is None or level.default_subsector is None:
        return request, False
    employer = replace(request.employer, subsector=level.default_subsector)
    return replace(request, employer=employer), True
