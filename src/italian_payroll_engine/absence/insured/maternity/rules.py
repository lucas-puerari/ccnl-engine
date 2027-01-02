"""The maternity top-up of a CCNL that pays it to some workers alone.

Multiservizi art. 52: "Per le lavoratrici con mansioni impiegatizie si applica
[...] corresponsione della retribuzione intera per i primi 4 mesi di assenza".
The others have the indemnity of the law, the clause leaving them out; so has
who stays away after the birth longer than the CCNL allows (Tessile-moda
artigianato art. 65, ceramica).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.category.rules import CATEGORY_FACT

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
    from italian_payroll_engine.employment.category.models import WorkerCategory

__all__ = ["MATERNITY_CATEGORY_UNKNOWN", "top_up_of_category"]

#: The CCNL tops up some categories and the worker's is not known.
MATERNITY_CATEGORY_UNKNOWN = "maternity_category_unknown"


def top_up_of_category(
    treatment: InsuredAbsenceRules | None,
    category: WorkerCategory | None,
    leave_from: date,
    paid_from: date,
    *,
    long_absence: bool | None = None,
) -> tuple[MaternityRules | None, tuple[CalculationIssue, ...]]:
    """Return the maternity rules for a worker of ``category``, and what the run asks.

    Args:
        treatment: The insured absences of the CCNL.
        category: The category of the worker, ``None`` when not known.
        leave_from: First day of the whole leave, the top-up counts from.
        paid_from: First day of the leave the run pays.
        long_absence: Whether the absence after the birth is longer than the
            CCNL allows, ``None`` when not stated.

    Returns:
        The rules of ``treatment``, or a copy without the top-up of the leave
        for a ``long_absence`` where the CCNL limits it, for a category the clause
        leaves out and for one not known, with an issue naming it.  The holiday
        keeps its own categories.  Past the last day of the top-up the category no
        longer changes the pay, so nothing is asked.
    """
    rules = None if treatment is None else treatment.maternity
    if rules is None:
        return None, ()
    if long_absence and rules.longest_absence_after_birth is not None:
        return _without_top_up(rules), ()
    if not rules.integration_categories:
        return rules, ()
    if category in rules.integration_categories:
        return rules, ()
    asked = category is None and not _past_top_up(rules, leave_from, paid_from)
    return _without_top_up(rules), (_unknown(),) if asked else ()


def _without_top_up(rules: MaternityRules) -> MaternityRules:
    return rules.model_copy(
        update={
            "integration_rate": None,
            "integration_rate_changes": (),
            "integration_days": None,
            "integration_months": None,
            "integration_whole_leave": False,
            "longest_absence_after_birth": None,
            "next_integration_rate": None,
            "next_integration_days": None,
            "next_integration_months": None,
            "extra_months_withheld": False,
        }
    )


def _past_top_up(rules: MaternityRules, leave_from: date, paid_from: date) -> bool:
    if rules.next_integration_rate is not None or rules.extra_months_withheld:
        return False
    last = rules.integration_end(leave_from)
    return last is not None and paid_from > last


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
