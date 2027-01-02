"""The caps a CCNL sets on a disciplinary fine below the legal one."""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["FineCap"]


class FineCap(BaseModel):
    """A cap on the fines of some levels, a share of a day or hours of pay.

    Commercio, protocollo operatori di vendita art. 22 point 3: "multa in
    misura non eccedente l'importo di mezza giornata di retribuzione"; art. 7
    a), for an unjustified absence of up to three days: "multa non eccedente
    un importo pari al 10% (dieci per cento) della retribuzione stessa", the
    "retribuzione giornaliera di fatto" of the same sentence.  Terme art. 62
    II b): "multa fino a tre ore di normale retribuzione".  Federmeccanica
    Titolo VII art. 8 c): "multa non superiore a tre ore di retribuzione oraria
    calcolata sul minimo tabellare".

    Attributes:
        levels: Level codes the clause applies to.
        category: Worker category when the clause distinguishes office workers.
        daily_share: Share of one day of pay the fine may reach, the monthly
            pay over the days of the CCNL absence rule; ``None`` with
            :attr:`hours`.
        hours: Hours of the CCNL hourly base the fine may reach, instead.
        monthly_thirtieths: Thirtieths of fixed monthly pay, in place of
            the general cap in hours (a special statutory regime).
        amount: The most the fine may reach in euro, in place of the general cap
            in hours (Area Sanità 2019-2021 art. 49 c. 4: "multa da € 200 a € 500").
        minimum_amount: The least such a fine may be.
        of_minimum: Whether the hours are of the minimo tabellare alone, over
            the divisor of the hourly base.
        derived_weekly_hours: Full-time weekly hours for a fine-only derived
            cap when the agreement states no verified hourly divisor.
        derived_annual_hours: Annual hours instead of weekly hours, for the
            same fine-only cap.
        unjustified_absence: Whether the cap is that of the fine for an
            unjustified absence; ``False`` for the other fines, that one
            included without a cap of its own.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    category: str | None = None
    daily_share: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(1))
    hours: Decimal | None = Field(default=None, gt=Decimal(0))
    monthly_thirtieths: int | None = Field(default=None, gt=0, le=30)
    amount: Decimal | None = Field(default=None, gt=Decimal(0))
    minimum_amount: Decimal | None = Field(default=None, gt=Decimal(0))
    of_minimum: bool = False
    derived_weekly_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    derived_annual_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    unjustified_absence: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_measure(self) -> Self:
        """Require one measure of the cap, and its qualifiers to fit it.

        Returns:
            The cap.

        Raises:
            ValueError: With more than one or none, a share of the minimo, or a
                minimum amount that is not under the maximum one.
        """
        measures = (
            self.daily_share,
            self.hours,
            self.monthly_thirtieths,
            self.amount,
        )
        if sum(value is not None for value in measures) != 1:
            msg = (
                "a fine cap needs exactly one measure: daily share, hours, "
                "thirtieths or amount"
            )
            raise ValueError(msg)
        if self.minimum_amount and self.minimum_amount >= (self.amount or 0):
            msg = "the minimum amount of a fine is under its maximum amount"
            raise ValueError(msg)
        if self.of_minimum and self.hours is None:
            msg = "of_minimum is of a fine cap in hours"
            raise ValueError(msg)
        if (
            self.derived_weekly_hours is not None
            and self.derived_annual_hours is not None
        ):
            msg = "a fine-only derived cap needs weekly or annual hours, not both"
            raise ValueError(msg)
        if (
            self.derived_weekly_hours is not None
            or self.derived_annual_hours is not None
        ) and self.hours is None:
            msg = "a fine-only derived cap needs a cap in hours"
            raise ValueError(msg)
        return self
