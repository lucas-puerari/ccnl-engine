"""A prorated calendar-year leave bank under a fixed-term employment."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm


@dataclass(frozen=True)
class TermLeaveDates:
    """The hire date and agreed term, including extensions, for a leave bank."""

    hired_on: date | None
    contract: FixedTerm


class TermLeaveBank(BaseModel):
    """Minimum continuous term, then an entitlement by overlap with the year."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    minimum_months: int = Field(ge=1)
    round_half_up_only: bool = False
    provenance: RuleProvenance

    def limit(self, annual: Decimal, dates: TermLeaveDates, day: date) -> Decimal:
        """Prorate the bank by the inclusive days of the agreed term in the year.

        Returns:
            Zero on a short term or a date outside it, otherwise the prorated
            limit. Where set, fractions of at least half a unit round up.

        Raises:
            MissingRequiredFactError: When the agreed term cannot be dated.
        """
        hired, contract = dates.hired_on, dates.contract
        end = contract.term_ends_on
        if hired is not None and end is None and contract.planned_months is not None:
            end = day_after_months(hired, contract.planned_months) - timedelta(days=1)
        if hired is None or end is None:
            msg = "Fixed-term leave needs hire date and agreed expiry or planned months"
            raise MissingRequiredFactError(msg, feature="leave")
        cutoff = day_after_months(hired, self.minimum_months) - timedelta(days=1)
        if end < cutoff or not hired <= day <= end:
            return Decimal(0)
        first, last = date(day.year, 1, 1), date(day.year, 12, 31)
        overlap = (min(end, last) - max(hired, first)).days + 1
        limit = annual * overlap / ((last - first).days + 1)
        if self.round_half_up_only:
            return max(limit, limit.to_integral_value(rounding=ROUND_HALF_UP))
        return limit
