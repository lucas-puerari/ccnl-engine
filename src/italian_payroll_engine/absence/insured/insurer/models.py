"""Agreement-specific rates for insurers other than INAIL."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class InsurerBand(BaseModel):
    """An insurer share starting on a day after the accident."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int = Field(ge=1)
    rate: Decimal = Field(ge=0, le=1)


def check_bands(bands: tuple[InsurerBand, ...], waiting: int | None) -> None:
    """Require ordered bands starting immediately after the waiting period.

    Raises:
        ValueError: When bands are out of order or the first day is wrong.
    """
    if not bands:
        return
    starts = [band.day_from for band in bands]
    if waiting is None or starts[0] != waiting + 1 or starts != sorted(set(starts)):
        msg = "insurer bands must start after waiting days in order"
        raise ValueError(msg)
