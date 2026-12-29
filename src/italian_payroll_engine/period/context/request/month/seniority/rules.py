"""The seniority of each stretch of a month whose level changes inside it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.seniority.promotion.rules import (
    moved,
    trail_of,
    with_promotion,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.seniority.inputs import SeniorityFact

__all__ = ["stretch_seniorities"]


def stretch_seniorities(
    request: PeriodCalculationRequest,
) -> tuple[SeniorityFact | None, ...]:
    """Return the seniority each stretch of the month of ``request`` is paid at.

    A year plan states it on each stretch.  Else a stretch at the level of
    the request has its seniority, and one at another level has it with the
    promotion of the change of level of the month that led there, if any
    (:func:`~italian_payroll_engine.seniority.promotion.rules.moved`).

    Returns:
        One seniority per ``month_segments``, in their order; ``None`` for
        each when neither states one.
    """
    seniority, segments = request.seniority, request.month_segments
    trail = trail_of(segments[0].level_code, None)
    found = []
    for segment in segments:
        trail = moved(trail, segment.level_code, segment.starts_on)
        own = segment.level_code == request.level_code
        stated = segment.seniority or (seniority if own else None)
        found.append(stated or with_promotion(seniority, trail))
    return tuple(found)
