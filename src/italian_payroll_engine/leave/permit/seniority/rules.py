"""Permit hours a year granted by the length of service.

Federmeccanica 22 November 2025, Tit. III art. 5 (p. 114): from 1 January
2027 the worker with more than 10 years of service has 8 hours a year more,
the worker with more than 18 "40 ore complessive, comprensivi del giorno di
permesso già riconosciuto in ragione di un'anzianità di servizio oltre i 10
anni", in place of the extra ferie of art. 10.
"""

from __future__ import annotations

from datetime import date  # noqa: TC003
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["SeniorityHours", "seniority_hours"]

_ZERO = Decimal(0)


class SeniorityHours(BaseModel):
    """Hours a year added to a permit bucket from a length of service.

    Attributes:
        service_months_min: Months of recognised service that open the tier.
        hours: Hours a year of a full-time worker, on top of the base hours;
            the highest tier reached replaces the lower ones.
        valid_from: First day of the tier; ``None`` leaves it open.
        valid_until: Day the tier ends (exclusive); ``None`` leaves it open.
        provenance: Source of the hours.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    service_months_min: int = Field(ge=1)
    hours: Decimal = Field(gt=_ZERO)
    valid_from: date | None = None
    valid_until: date | None = None
    provenance: RuleProvenance | None = None

    def in_force(self, day: date) -> bool:
        """Return whether the tier applies on ``day``.

        Returns:
            ``True`` from ``valid_from`` up to ``valid_until`` (exclusive).
        """
        after = self.valid_from is None or self.valid_from <= day
        return after and (self.valid_until is None or day < self.valid_until)


def seniority_hours(
    tiers: tuple[SeniorityHours, ...], service_months: int | None, day: date
) -> tuple[Decimal, bool]:
    """Return the hours a year of the length of service, and whether exact.

    Returns:
        The hours of the highest tier in force on ``day`` the worker
        reached, none below the first; none, inexactly, when a tier is in
        force and the service is not known.
    """
    active = [t for t in tiers if t.in_force(day)]
    if service_months is None:
        return _ZERO, not active
    reached = [t for t in active if t.service_months_min <= service_months]
    if not reached:
        return _ZERO, True
    return max(reached, key=lambda t: t.service_months_min).hours, True
