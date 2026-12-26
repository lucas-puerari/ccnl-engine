"""The longer normal week a role is paid by its hours."""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["RoleWeek"]


class RoleWeek(BaseModel):
    """A normal week the CCNL leaves to the firm, up to a limit, for a role.

    Chimica affini PMI art. 16 C (CCNL 17 December 2009, PDF p. 137): the
    discontinuous workers have a week of at most 48 hours, whose hours "oltre
    l'orario contrattuale degli altri lavoratori saranno compensate con quote
    orarie di retribuzione normale".  No list of weeks as in ``week_divisors``:
    the minimo and the scatti follow the hours of the worker's own week.

    Attributes:
        role: ``Employment.roles`` code of the workers.
        weekly_hours: Week of the other workers, which the monthly pay is of.
        up_to: Longest week paid this way.
        elsewhere: The text that holds the clause of a sub-sector and is not
            held, by its code (art. 16, note 1, p. 136: "Per il settore concia
            vedi allegato n. 10 del CCNL 5 ottobre 2006"): the role is refused
            there, and a run that states no sub-sector says so.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(min_length=1)
    weekly_hours: Decimal = Field(gt=Decimal(0))
    up_to: Decimal
    elsewhere: dict[str, str] = Field(default_factory=dict)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _longer(self) -> Self:
        """Reject a limit that leaves no longer week.

        Returns:
            The validated instance.

        Raises:
            ValueError: When ``up_to`` is not above ``weekly_hours``.
        """
        if self.up_to <= self.weekly_hours:
            msg = f"a role week is longer than {self.weekly_hours}; got {self.up_to}"
            raise ValueError(msg)
        return self

    def share(self, hours: Decimal) -> Decimal | None:
        """Return the share of the monthly pay a week of ``hours`` is paid.

        Returns:
            ``hours`` over the week of the others; ``None`` for a week that is
            not longer, or longer than the limit.
        """
        if not self.weekly_hours < hours <= self.up_to:
            return None
        return hours / self.weekly_hours
