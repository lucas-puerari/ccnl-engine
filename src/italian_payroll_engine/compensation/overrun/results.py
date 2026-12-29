"""The surcharge of a run and what it adds to the totals."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.holiday_bonus.services import (
    HolidayBonusSettlement,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.event.total.handlers import _EventTotals

__all__ = ["OverrunSurcharge"]


@dataclass(frozen=True)
class OverrunSurcharge(HolidayBonusSettlement):
    """An amount of the run, its bases and decision, with its notice."""

    issues: tuple[CalculationIssue, ...] = ()

    def with_notice(self, issue: CalculationIssue) -> OverrunSurcharge:
        """Return the surcharge with ``issue``.

        Returns:
            A copy of the surcharge.
        """
        return replace(self, issues=(*self.issues, issue))

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` with the surcharge in its bases and the notice.

        Returns:
            A copy of ``totals``.
        """
        added = HolidayBonusSettlement.added_to(self, totals)
        return replace(added, issues=added.issues + self.issues)
