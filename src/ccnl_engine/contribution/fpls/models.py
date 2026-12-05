"""IVS bases and solidarity of the Fondo pensioni lavoratori dello spettacolo.

INPS circ. 6/2026 par. 10: for the workers enrolled after 1995 a
solidarity of 5% (2.50% employer, 2.50% worker, D.Lgs. 182/1997 art. 1
c. 14) and of 0.50% of the worker (D.Lgs. 175/2023 art. 7 c. 1) falls on the
yearly pay above the massimale of L. 335/1995 art. 2 c. 18; for those
enrolled by 1995 the IVS base is the daily massimale of the band of the
daily pay, and the same solidarity falls on the daily pay above it.
"""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.types import NonNegativeRate

__all__ = ["FplsDailyBand", "FplsRules"]


class FplsDailyBand(BaseModel):
    """One band of the daily pay of a worker enrolled by 1995.

    Attributes:
        above: Daily pay the band starts above.
        massimale: Daily IVS base of the band.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    above: Decimal = Field(gt=Decimal(0))
    massimale: Decimal = Field(gt=Decimal(0))


class FplsRules(BaseModel):
    """The FPLS rules on the pay above the massimali.

    Attributes:
        solidarity_employer_rate: Employer solidarity on the excess.
        solidarity_employee_rate: Worker solidarity on the excess (the 2.50%
            and the 0.50%).
        daily_bands: Bands of the daily pay of the workers enrolled by 1995,
            by ascending ``above``.
        days_per_month: Days the monthly pay is spread over to give the daily
            pay (maintainer decision of 2026-12-05: 26).
        provenance: Where the rules are read from.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    solidarity_employer_rate: NonNegativeRate
    solidarity_employee_rate: NonNegativeRate
    daily_bands: tuple[FplsDailyBand, ...] = Field(min_length=1)
    days_per_month: int = Field(default=26, ge=1)
    provenance: RuleProvenance | None = None
