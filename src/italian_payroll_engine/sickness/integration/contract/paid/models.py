"""Proportional sick-pay bands of an appointment paid for limited days."""

from __future__ import annotations

from datetime import date
from math import ceil
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.band.models import (
        SicknessSeniorityBand,
    )


class PaidPeriodProportion(BaseModel):
    """Scale each pay tier to the statutory paid days, not the job comporto.

    ``reference_days`` is the total treatment days of the ordinary band;
    ``minimum_days`` and ``maximum_days`` bound the paid reference period.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    reference_days: int = Field(ge=1)
    minimum_days: int = Field(ge=1)
    maximum_days: int = Field(ge=1)
    full_under_months: int = Field(ge=1)
    provenance: RuleProvenance

    def paid_days(self, prior_worked_days: int | None) -> int:
        """Return the statutory paid days, the certain minimum if unknown.

        Returns:
            The prior days clamped between the minimum and maximum.
        """
        return min(max(prior_worked_days or 0, self.minimum_days), self.maximum_days)

    def band(
        self,
        ordinary: SicknessSeniorityBand,
        prior_worked_days: int | None,
        started_on: date,
        certified_until: date,
    ) -> SicknessSeniorityBand:
        """Return full and reduced tiers proportioned to the paid period.

        Returns:
            The band's pay days scaled upward at fractional boundaries,
            without changing its job-retention limit. An absence shorter
            than ``full_under_months`` receives full pay within that period.
        """
        paid = self.paid_days(prior_worked_days)
        short = certified_until < day_after_months(started_on, self.full_under_months)
        full = (
            paid if short else ceil(ordinary.full_pay_days * paid / self.reference_days)
        )
        steps = (
            ()
            if short
            else tuple(
                step.model_copy(
                    update={
                        "day_from": ceil(
                            (step.day_from - 1) * paid / self.reference_days
                        )
                        + 1,
                        "day_until": (
                            None
                            if step.day_until is None
                            else ceil((step.day_until - 1) * paid / self.reference_days)
                            + 1
                        ),
                    }
                )
                for step in ordinary.steps
            )
        )
        return ordinary.model_copy(update={"full_pay_days": full, "steps": steps})
