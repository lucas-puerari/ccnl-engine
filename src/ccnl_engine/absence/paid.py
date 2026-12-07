"""Absences the employer pays a share of, by their reason.

Unionmeccanica-Confapi art. 58 bis (ipotesi of 4 June 2026, PDF p. 30): the
leave for the sickness of a child of at most 4 years (D.Lgs. 151/2001 art.
47, unpaid by law) earns, for at most 3 days a year, "una indennità a carico
azienda pari al 50% della normale retribuzione" from 1 January 2027, 80%
from 1 January 2028.  An ``AbsenceEvent`` of that reason deducts the pay of
its hours less that share.
"""

from __future__ import annotations

import itertools
from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["PaidAbsence", "PaidShare", "paid_share"]


class PaidShare(BaseModel):
    """The share of the pay of an absence the employer pays from a day.

    Attributes:
        valid_from: First day of the absence the share holds for.
        share: Share of the normal pay paid, above 0 and below 1.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    share: Decimal = Field(gt=Decimal(0), lt=Decimal(1))


class PaidAbsence(BaseModel):
    """An absence of a reason the CCNL pays in part.

    Attributes:
        reason: The ``AbsenceEvent.reason`` code, lower snake case.
        shares: The shares from their days, in increasing order.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    reason: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    shares: tuple[PaidShare, ...] = Field(min_length=1)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _increasing(self) -> Self:
        days = [s.valid_from for s in self.shares]
        if any(b <= a for a, b in itertools.pairwise(days)):
            msg = f"paid absence shares must increase in date; got {days}"
            raise ValueError(msg)
        return self


def paid_share(paid: tuple[PaidAbsence, ...], reason: str | None, day: date) -> Decimal:
    """Return the share of the pay of an absence of ``reason`` on ``day``.

    Returns:
        The share in force on ``day`` for the reason; zero for an absence
        without a reason, of a reason the CCNL does not pay, or before its
        first share.
    """
    rule = next((p for p in paid if p.reason == reason), None)
    shares = [] if rule is None else [s for s in rule.shares if s.valid_from <= day]
    return shares[-1].share if shares else Decimal(0)
