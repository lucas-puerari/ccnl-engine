"""A day-gated band of the sick-pay integration of an episode."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["SicknessDayBand"]


class SicknessDayBand(BaseModel):
    """One day-gated sick-pay integration band of an episode.

    The days of an episode (relapses continuing it) from ``day_from`` up to
    ``day_until`` (exclusive) take ``integration_rate``, e.g. Commercio
    Art. 187: 75% from day 4 to day 20, 100% from day 21.

    Attributes:
        day_from: First episode day of the band (1-indexed).
        day_until: First episode day past the band; ``None`` is open-ended.
        integration_rate: Target fraction of the daily pay of the band.
        gross_basis: On a ``net_basis`` rule, the band is of the gross pay.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int = Field(ge=1)
    day_until: int | None = Field(default=None, ge=2)
    integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    gross_basis: bool = False

    def holds(self, index: int) -> bool:
        """Return whether episode day ``index`` falls in the band.

        Returns:
            ``True`` from :attr:`day_from` up to :attr:`day_until`.
        """
        return self.day_from <= index and (
            self.day_until is None or index < self.day_until
        )
