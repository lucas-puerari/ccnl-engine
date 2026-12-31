"""How a CCNL makes the ferie accrue, and the months its leave year runs over."""

from __future__ import annotations

from datetime import date  # noqa: TC003
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.leave.types import MonthCredit  # noqa: TC001
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["FerieAccrual"]


class FerieAccrual(BaseModel):
    """How the ferie days of the year accrue month by month.

    Attributes:
        month_credit: Which months accrue a twelfth of the days; ``None``
            when the text does not say: a month served in part accrues
            nothing and the accrual is not exact.
        settlement_step: Days the ferie accrued round up to when the
            employment ends: half a day in Logistica (art. 24 c. 3), a
            hundredth in Autoscuole (art. 22 c. 5: "al secondo decimale
            superiore nel caso di pagamento per cessazione di rapporto");
            ``None`` does not round them.
        first_month: First month of the leave year of every bucket (FISM art.
            64: "La maturazione avverrà dal 1° settembre al 31 agosto di ogni
            anno", 9); 1 is the calendar year.
        operaio_service_share: Share of the service as an operaio before the
            passage to impiegato the days count (Chimica PMI art. 9); ``None`` all.
        whole_month_absence: Source of the rule that a partial unpaid absence
            does not cut the ferie twelfth of an otherwise qualifying month.
        sickness_after_six_months: Source of the calendar-year rule that stops
            a twelfth for each whole sick month after six and takes back the
            first six twelfths when the entire year was sick; absent otherwise.
        provenance: Source of the twelfths and of the month rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    month_credit: MonthCredit | None = None
    settlement_step: Decimal | None = Field(default=None, gt=Decimal(0))
    operaio_service_share: Decimal | None = Field(
        default=None, ge=Decimal(0), lt=Decimal(1)
    )
    first_month: int = Field(default=1, ge=1, le=12)
    provenance: RuleProvenance | None = None
    sickness_after_six_months: RuleProvenance | None = None
    whole_month_absence: RuleProvenance | None = None

    def year_of(self, day: date) -> int:
        """Return the leave year of ``day``, named by the year it ends in.

        Returns:
            The calendar year of ``day``, or the next one from
            :attr:`first_month` on, when the leave year starts after January.
        """
        return day.year + (1 < self.first_month <= day.month)
