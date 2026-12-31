"""Fixed-term sick-pay days earned per rounded month of contract."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.integration.band.models import SicknessDayBand
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.integration.band.models import (
        SicknessSeniorityBand,
    )


class RoundedTermPay(BaseModel):
    """Set full and reduced pay banks without replacing job protection."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    full_days_per_month: int = Field(ge=1)
    reduced_days_per_month: int = Field(ge=1)
    round_above_days: int = Field(ge=0, le=30)
    provenance: RuleProvenance

    def months(self, worker: SicknessWorker) -> int | None:
        """Count the agreed term by calendar months.

        Returns:
            Complete months plus any qualifying dated remainder, or stated months.
        """
        start, end = worker.hired_on, worker.term_ends_on
        if start is None or end is None:
            return worker.contract_months
        stop = end + timedelta(days=1)
        months = (stop.year - start.year) * 12 + stop.month - start.month
        months -= day_after_months(start, months) > stop
        remainder = (stop - day_after_months(start, months)).days
        return months + (remainder > self.round_above_days)

    def band(self, band: SicknessSeniorityBand, months: int) -> SicknessSeniorityBand:
        """Replace pay banks proportionally to the number of months.

        Returns:
            A pay band with unchanged job-protection limits.
        """
        full = months * self.full_days_per_month
        paid = full + months * self.reduced_days_per_month
        stop = SicknessDayBand(day_from=paid + 1, integration_rate=Decimal(0))
        special = None if band.serious_full_pay_days is None else paid
        return band.model_copy(
            update={
                "full_pay_days": full,
                "steps": (stop,),
                "serious_full_pay_days": special,
            }
        )
