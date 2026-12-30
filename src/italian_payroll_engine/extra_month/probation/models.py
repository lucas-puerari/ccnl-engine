"""Signed exclusions of additional-month settlements on probation exit."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ProbationExitExclusion"]


class ProbationExitExclusion(BaseModel):
    """The signed exclusion, limited to its installments and workers.

    An empty category set covers all categories. A restricted clause covers
    an unstated category only when the agreement defaults to the covered pay.
    A settlement-only clause removes final ratei, without rejecting an
    ordinary extra-month run on the basis of its payment date.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kinds: frozenset[ExtraMonthKind] = Field(min_length=1)
    categories: frozenset[WorkerCategory] = frozenset()
    applies_to_apprentices: bool = True
    applies_to_unknown_category: bool = False
    settlement_only: bool = False
    valid_from: date
    provenance: RuleProvenance

    def covers(self, category: WorkerCategory | None, *, apprentice: bool) -> bool:
        """Check scope without guessing a missing category.

        Returns:
            Whether the clause covers the identified worker.
        """
        if apprentice and not self.applies_to_apprentices:
            return False
        if category is None and self.applies_to_unknown_category:
            return True
        return not self.categories or category in self.categories
