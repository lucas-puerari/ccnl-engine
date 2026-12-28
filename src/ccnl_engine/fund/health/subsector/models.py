"""The employers a contractual fund is for, by their sub-sector.

A section of a CCNL may give its employers funds of their own in place of
the general ones: Logistica, "Sezione quarta - artigiana" (arts. 1-2), has
the artisan firms pay the EBNA and SAN.ARTI., where the others pay the
Ebilog and the Sanilog (arts. 51-52).
"""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

__all__ = ["EmployerSubsectors"]


class EmployerSubsectors(BaseModel):
    """The sub-sectors of ``EmployerProfile.subsector`` a fund is for.

    An unstated sub-sector is the main sector of the CCNL: it takes the
    funds of every employer and none of a sub-sector.

    Attributes:
        subsectors: Sub-sectors whose employers alone owe the fund; empty
            for every employer.
        excluded_subsectors: Sub-sectors whose employers do not owe it, a
            fund of their own standing in its place.
        reduced_pattern_subsectors: Sub-sectors whose workers on a vertical
            or mixed part time take the reduced shares (Fondo Est: the
            school canteens, 12 EUR until the end of 2028).

    Raises:
        ValueError: When both are stated.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    subsectors: frozenset[str] = frozenset()
    excluded_subsectors: frozenset[str] = frozenset()
    reduced_pattern_subsectors: frozenset[str] = frozenset()

    @model_validator(mode="after")
    def _check_one(self) -> Self:
        if self.subsectors and self.excluded_subsectors:
            msg = "a fund states subsectors or excluded_subsectors, not both"
            raise ValueError(msg)
        return self

    def covers_subsector(self, subsector: str | None) -> bool:
        """Return whether an employer of ``subsector`` owes the fund.

        Returns:
            ``False`` for a fund of other sub-sectors, for one of any when
            ``subsector`` is ``None``, and for an excluded sub-sector.
        """
        if self.subsectors:
            return subsector in self.subsectors
        return subsector not in self.excluded_subsectors
