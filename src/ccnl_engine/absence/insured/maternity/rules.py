"""The maternity top-up of a CCNL that pays it to some categories alone.

Multiservizi art. 52: "Per le lavoratrici con mansioni impiegatizie si applica
[...] corresponsione della retribuzione intera per i primi 4 mesi di assenza".
The others have the indemnity of the law, the clause leaving them out.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.employment.fact.category.rules import CATEGORY_FACT

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.maternity_rules import MaternityRules
    from ccnl_engine.absence.insured.models import InsuredAbsenceRules
    from ccnl_engine.employment.category.models import WorkerCategory

__all__ = ["MATERNITY_CATEGORY_UNKNOWN", "top_up_of_category"]

#: The CCNL tops up some categories and the worker's is not known.
MATERNITY_CATEGORY_UNKNOWN = "maternity_category_unknown"


def top_up_of_category(
    treatment: InsuredAbsenceRules | None, category: WorkerCategory | None
) -> tuple[MaternityRules | None, tuple[CalculationIssue, ...]]:
    """Return the maternity rules for a worker of ``category``, and what the run asks.

    Returns:
        The rules of ``treatment``, or a copy without the top-up of the leave
        for a category the clause leaves out and for one not known, with an
        issue naming it.  The holiday keeps its own categories.
    """
    rules = None if treatment is None else treatment.maternity
    if rules is None or not rules.integration_categories:
        return rules, ()
    if category in rules.integration_categories:
        return rules, ()
    law = rules.model_copy(
        update={
            "integration_rate": None,
            "integration_days": None,
            "integration_months": None,
            "integration_whole_leave": False,
            "next_integration_rate": None,
            "next_integration_days": None,
            "next_integration_months": None,
            "extra_months_withheld": False,
        }
    )
    return law, () if category is not None else (_unknown(),)


def _unknown() -> CalculationIssue:
    return CalculationIssue(
        code=MATERNITY_CATEGORY_UNKNOWN,
        capability="maternity_leave",
        message=(
            "the CCNL tops up the maternity leave of some categories of workers, "
            "and neither the level nor the request gives the category: the leave "
            "is paid without the top-up; state Employment.category"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=CATEGORY_FACT,
    )
