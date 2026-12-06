"""IVS bases and solidarity of the Fondo pensioni lavoratori dello spettacolo.

INPS circ. 6/2026 par. 10: for the workers enrolled after 1995 a
solidarity of 5% (2.50% employer, 2.50% worker, D.Lgs. 182/1997 art. 1
c. 14) and of 0.50% of the worker (D.Lgs. 175/2023 art. 7 c. 1) falls on the
yearly pay above the massimale of L. 335/1995 art. 2 c. 18; for those
enrolled by 1995 the IVS base is the daily massimale of the band of the
daily pay, and the same solidarity falls on the daily pay above it.

D.Lgs. 175/2023 art. 7 (INPS circ. 56/2024 par. 2.1 and 2.3): from 1
January 2024 the employer of a fixed-term worker the decree names (art. 1:
group A of D.Lgs. 182/1997 and the group B qualifications of D.M. 25 July
2023) owes the discontinuity contribution (IDIS) of 1% and the additional
NASpI of L. 92/2012 art. 2 c. 28 at 1.10% in place of 1.40%, neither under
the massimale.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.types import NonNegativeRate, PercentageRate

__all__ = [
    "FplsDailyBand",
    "FplsDiscontinuity",
    "FplsDiscontinuousWorkers",
    "FplsRules",
]


class FplsDailyBand(BaseModel):
    """One band of the daily pay of a worker enrolled by 1995.

    Attributes:
        above: Daily pay the band starts above.
        massimale: Daily IVS base of the band.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    above: Decimal = Field(gt=Decimal(0))
    massimale: Decimal = Field(gt=Decimal(0))


class FplsDiscontinuity(BaseModel):
    """The contributions of a fixed-term worker of D.Lgs. 175/2023 art. 1.

    Attributes:
        employer_rate: Discontinuity contribution (IDIS) of the employer,
            on the whole INPS base.
        fixed_term_additional_rate: Additional NASpI in place of the rate
            of L. 92/2012 art. 2 c. 28; the renewal increase stays.
        provenance: Where the rates are read from.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employer_rate: NonNegativeRate
    fixed_term_additional_rate: PercentageRate
    provenance: RuleProvenance | None = None


class FplsDiscontinuousWorkers(BaseModel):
    """The workers of a CCNL whose fixed term owes the IDIS regime.

    A fixed-term worker is admitted when its category is in
    :attr:`categories` whatever the subsector, or its employer is of a
    subsector in :attr:`subsectors` whatever the category.

    Attributes:
        categories: Categories whose every FPLS qualification is admitted.
        subsectors: Employer subsectors (``EmployerProfile.subsector``)
            whose every employee is admitted.
        provenance: Where the mapping is read from.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    categories: frozenset[WorkerCategory] = frozenset()
    subsectors: frozenset[str] = frozenset()
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _admits_someone(self) -> Self:
        """Reject a mapping that admits nobody.

        Returns:
            The validated instance.

        Raises:
            ValueError: When neither categories nor subsectors are given.
        """
        if not self.categories and not self.subsectors:
            msg = "fpls_discontinuity needs categories or subsectors"
            raise ValueError(msg)
        return self

    def admits(self, category: WorkerCategory | None, subsector: str | None) -> bool:
        """Return whether a worker of ``category`` and ``subsector`` is admitted.

        Returns:
            ``True`` when either fact is in its admitted set.
        """
        return category in self.categories or subsector in self.subsectors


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
        discontinuity: The IDIS regime of the admitted fixed terms.
        provenance: Where the rules are read from.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    solidarity_employer_rate: NonNegativeRate
    solidarity_employee_rate: NonNegativeRate
    daily_bands: tuple[FplsDailyBand, ...] = Field(min_length=1)
    days_per_month: int = Field(default=26, ge=1)
    discontinuity: FplsDiscontinuity | None = None
    provenance: RuleProvenance | None = None
