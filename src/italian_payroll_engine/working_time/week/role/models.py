"""The longer normal week a role is paid by its hours."""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["LowerWeek", "RoleWeek"]


class LowerWeek(BaseModel):
    """The hours of a role that begin sooner for who has a shorter longer week.

    Chimica affini PMI, annex 10 of the CCNL of 5 October 2006 (the tanneries): "le
    ore comprese rispettivamente tra le 48 e le 60 settimanali o quelle tra le 45 e
    54 settimanali".

    Attributes:
        subsectors: Sub-sectors of the employer the clause is of.
        up_to: Longest normal week of these workers.
        band_from: Weekly hours each overtime band begins from, by the hours it
            begins from for the others.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    subsectors: tuple[str, ...] = Field(min_length=1)
    up_to: Decimal = Field(gt=Decimal(0))
    band_from: dict[Decimal, Decimal] = Field(min_length=1)
    provenance: RuleProvenance


class RoleWeek(BaseModel):
    """A normal week the CCNL leaves to the firm, up to a limit, for a role.

    Chimica affini PMI art. 16 C (CCNL 17 December 2009, PDF p. 137): the
    discontinuous workers have a week of at most 48 hours, whose hours "oltre
    l'orario contrattuale degli altri lavoratori saranno compensate con quote
    orarie di retribuzione normale".  No list of weeks as in ``week_divisors``:
    the minimo and the scatti follow the hours of the worker's own week.

    Attributes:
        role: ``Employment.roles`` code of the workers.
        resident_role: An optional second role eligible for the longer week.
        weekly_hours: Week of the other workers, which the monthly pay is of.
        up_to: Longest week paid this way.
        lower: The clause of the workers with a shorter limit, ``None`` without.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(min_length=1)
    resident_role: str | None = None
    weekly_hours: Decimal = Field(gt=Decimal(0))
    up_to: Decimal
    lower: LowerWeek | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _longer(self) -> Self:
        """Reject a limit that leaves no longer week, or a lower one past it.

        Returns:
            The validated instance.

        Raises:
            ValueError: When ``up_to`` is not above ``weekly_hours``, or that of
                ``lower`` is not between them.
        """
        if self.up_to <= self.weekly_hours:
            msg = f"a role week is longer than {self.weekly_hours}; got {self.up_to}"
            raise ValueError(msg)
        lower = self.lower
        if lower is not None and not self.weekly_hours < lower.up_to < self.up_to:
            msg = f"a lower week is within {self.weekly_hours} and {self.up_to}"
            raise ValueError(msg)
        return self

    def band_from(
        self, hours: Decimal, subsector: str | None
    ) -> dict[Decimal, Decimal]:
        """Return the hours the overtime bands begin from in a week of ``hours``.

        Returns:
            Those of :attr:`lower` for a week within its limit in one of its
            sub-sectors; empty for any other.
        """
        lower = self.lower
        if lower is None or subsector not in lower.subsectors or hours > lower.up_to:
            return {}
        return lower.band_from

    def share(self, hours: Decimal) -> Decimal | None:
        """Return the share of the monthly pay a week of ``hours`` is paid.

        Returns:
            ``hours`` over the week of the others; ``None`` for a week that is
            not longer, or longer than the limit.
        """
        if not self.weekly_hours < hours <= self.up_to:
            return None
        return hours / self.weekly_hours
