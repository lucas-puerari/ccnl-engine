"""The maternity top-up of a CCNL that owes it to some categories alone.

Multiservizi art. 52: "Per le lavoratrici con mansioni impiegatizie [...]
corresponsione della retribuzione intera per i primi 4 mesi di assenza".  The
other workers have the INPS indemnity and nothing more.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.count.rules import counted_from
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.employment.fact.category.rules import CATEGORY_FACT

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.inputs import MaternityLeaveEvent
    from ccnl_engine.absence.insured.maternity_rules import MaternityRules
    from ccnl_engine.employment.category.models import WorkerCategory

__all__ = ["MATERNITY_CATEGORY_UNKNOWN", "category_top_up"]

#: Issue of a top-up that goes by a category the run does not know.
MATERNITY_CATEGORY_UNKNOWN = "maternity_category_unknown"


def category_top_up(
    rules: MaternityRules | None,
    category: WorkerCategory | None,
    event: MaternityLeaveEvent,
    first: date,
) -> tuple[MaternityRules | None, tuple[CalculationIssue, ...]]:
    """Return the maternity rules of the worker, and what they ask.

    Args:
        rules: The maternity rules of the CCNL, ``None`` without any.
        category: Category of the worker, ``None`` when not known.
        event: The leave of the run.
        first: First day of the leave in the month.

    Returns:
        ``rules`` unchanged when the top-up is for every category or for the
        one of the worker; else without the top-up, and with an incomplete
        issue when the category is not known and the month has days of it.
    """
    if rules is None or not rules.integration_categories:
        return rules, ()
    if category in rules.integration_categories:
        return rules, ()
    end = rules.integration_end(counted_from(event))
    without = rules.without_top_up()
    if category is not None or end is None or first > end:
        return without, ()
    named = ", ".join(rules.integration_categories)
    return without, (
        CalculationIssue(
            code=MATERNITY_CATEGORY_UNKNOWN,
            capability="maternity_leave",
            message=(
                f"the CCNL tops up the maternity leave of some categories ({named}) "
                "alone, and neither the level nor the request gives the category: "
                "the leave is paid without the top-up; state Employment.category"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact=CATEGORY_FACT,
        ),
    )
