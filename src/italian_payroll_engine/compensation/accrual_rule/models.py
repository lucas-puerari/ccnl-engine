"""The CCNL clause on when a fraction of a month accrues a rateo."""

from __future__ import annotations

from datetime import date
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

__all__ = ["ExtraMonthAccrualRule"]

_SHORTEST_MONTH_DAYS = 28


class ExtraMonthAccrualRule(BaseModel):
    """When a month of an extra-month accrual window counts as a whole month.

    The CCNL clause on the ratei of the tredicesima and quattordicesima: a
    fraction of a month counts as a whole month when its days compare with
    ``min_days`` as ``comparison`` says, or, for the day-based comparisons,
    accrues its days.  The field is stored only
    when the signed text states it; without it the engine applies its
    default and the provenance inventory reports the rule as ``missing``.

    Attributes:
        min_days: Threshold in calendar days; ``None`` for a day-based
            comparison, which has none.
        comparison: How a month is counted (:class:`AccrualComparison`).
        working_days: The threshold counts the accruing days from Monday
            to Saturday instead of calendar days (CCNL Cooperative sociali
            art. 79: "superiore ai 15 giorni lavorativi", the week counted
            on six days by art. 60).
        unpaid_periods_deducted: The days of an absence without pay accrue
            nothing, whatever the caller says of the accrual (Turismo art.
            160 c. 3: "saranno detratti i ratei relativi ai periodi di
            assenza dal lavoro non retribuiti"); under ``working_days_26``
            each takes a twenty-sixth off the month.
        provenance: Source of the clause; ``missing`` is not allowed, a
            rule without a source is left out of the data instead.
        valid_from: First day the clause applies, when a renewal changed
            it; the months starting before it follow :attr:`previous`.
        previous: The clause of the months before :attr:`valid_from`.
        fourteenth: The clause of the quattordicesima, when it differs.
        fourteenth_after_probation: An end in the probation pays no ratei of
            the quattordicesima (Edilizia ANCE art. 64: "è dovuto all'impiegato
            non in prova un premio annuo").

    Raises:
        ValueError: When a full 28-day month would not count, when the
            threshold is below one day, when a threshold is set or left out
            against the comparison, or when the provenance is ``missing``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    min_days: int | None = None
    comparison: AccrualComparison
    working_days: bool = False
    unpaid_periods_deducted: bool = False
    provenance: RuleProvenance
    valid_from: date | None = None
    previous: ExtraMonthAccrualRule | None = None
    fourteenth: ExtraMonthAccrualRule | None = None
    fourteenth_after_probation: bool = False

    @model_validator(mode="after")
    def _check_threshold(self) -> Self:
        if self.provenance.status is ProvenanceStatus.MISSING:
            msg = "a stored accrual rule needs a source; omit it when missing"
            raise ValueError(msg)
        days = self.min_days
        if self.comparison.by_days:
            if days is not None or self.working_days:
                msg = f"{self.comparison.value}: omit min_days and working_days"
                raise ValueError(msg)
            return self
        more_than = self.comparison is AccrualComparison.MORE_THAN
        lowest, highest = (0, 27) if more_than else (1, _SHORTEST_MONTH_DAYS)
        if days is None or not lowest <= days <= highest:
            msg = (
                f"min_days must be between {lowest} and {highest} for "
                f"{self.comparison.value!r}; got {days}"
            )
            raise ValueError(msg)
        return self
