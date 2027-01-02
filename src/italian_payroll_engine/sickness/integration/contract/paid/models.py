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
    ``scale_by_contract`` uses the agreed term to scale the tiers, and
    tests the full-pay threshold against payable rather than certified days.
    ``initial_full_pay_floor`` applies that threshold even for a longer
    certificate, without enlarging the paid period. ``full_pay_floor_from``
    restricts the floor to episodes starting on or after that date.
    ``term_caps_protection`` applies the contract length and end to job
    protection independently.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    reference_days: int = Field(ge=1)
    minimum_days: int = Field(ge=1)
    maximum_days: int = Field(ge=1)
    full_under_months: int = Field(ge=1)
    provenance: RuleProvenance
    scale_by_contract: bool = False
    initial_full_pay_floor: bool = False
    full_pay_floor_from: date | None = None
    term_caps_protection: bool = False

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
        *,
        contract_days: int | None = None,
    ) -> SicknessSeniorityBand:
        """Return full and reduced tiers proportioned to the paid period.

        Returns:
            The band's pay days scaled upward at fractional boundaries,
            without changing its job-retention limit. An absence shorter
            than ``full_under_months`` receives full pay within that period.
        """
        paid = self.paid_days(prior_worked_days)
        cutoff = day_after_months(started_on, self.full_under_months)
        if self.scale_by_contract:
            scale = min(contract_days or self.reference_days, self.reference_days)
            paid = min(paid, scale)
            short = paid <= (cutoff - started_on).days
        else:
            scale, short = paid, certified_until < cutoff
        if short:
            return ordinary.model_copy(update={"full_pay_days": paid, "steps": ()})

        full = ceil(ordinary.full_pay_days * scale / self.reference_days)
        if self._has_full_pay_floor(started_on):
            full = max(full, (cutoff - started_on).days)
        full = min(paid, full)
        steps = []
        for step in ordinary.steps:
            first = 1 + ceil((step.day_from - 1) * scale / self.reference_days)
            stop = (
                None
                if step.day_until is None
                else 1 + ceil((step.day_until - 1) * scale / self.reference_days)
            )
            if self.scale_by_contract:
                if first > paid:
                    continue
                stop = min(stop or paid + 1, paid + 1)
            steps.append(step.model_copy(update={"day_from": first, "day_until": stop}))
        return ordinary.model_copy(
            update={"full_pay_days": full, "steps": tuple(steps)}
        )

    def _has_full_pay_floor(self, started_on: date) -> bool:
        return self.initial_full_pay_floor and (
            self.full_pay_floor_from is None or started_on >= self.full_pay_floor_from
        )
