"""Seniority increments the CCNL sets by a category the run does not know."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.category.rules import CATEGORY_FACT

if TYPE_CHECKING:
    from italian_payroll_engine.provenance.source.models import SourceLocation

__all__ = ["SENIORITY_CATEGORY_UNKNOWN", "increments_category_issue"]

#: Issue of increments the CCNL sets by a category the run does not know.
SENIORITY_CATEGORY_UNKNOWN = "seniority_category_unknown"


def increments_category_issue(
    capability: str, source: SourceLocation | None
) -> CalculationIssue:
    """Return the issue of increments that differ by an unknown category.

    Returns:
        An incomplete issue naming ``category``.
    """
    return CalculationIssue(
        code=SENIORITY_CATEGORY_UNKNOWN,
        capability=capability,
        message=(
            "the CCNL sets the seniority increments of the level by the "
            "category of the worker, which neither the level nor the "
            "request gives: the amounts shown leave them out; state "
            "Employment.category"
        ),
        status=CalculationStatus.INCOMPLETE,
        source=source,
        fact=CATEGORY_FACT,
    )
