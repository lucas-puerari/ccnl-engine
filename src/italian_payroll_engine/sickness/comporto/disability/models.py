"""The longer comporto of a worker with a certified disability.

Unionmeccanica-Confapi art. 55 point 3 (ipotesi of 4 June 2026, PDF pp.
27-28): for the workers with a certified disability (D.Lgs. 62/2024, L.
104/1992, L. 68/1999) "al momento del superamento del periodo di comporto
[...] (sia esso breve o prolungato) lo stesso verrà prolungato in base
all'anzianità di servizio maturata", by one month up to 3 years, one and a
half up to 6, two over 6; "Per tali periodi sarà riconosciuta una
integrazione a carico dell'azienda fino al raggiungimento del 50% della
normale retribuzione".  Unionchimica-Confapi art. 45 (ipotesi of 23 February
2026, PDF p. 11): 90 more days, without pay.

The worker's disability is ``SicknessWorker.disabled`` (the role
``certified_disability`` of ``Employment.roles``).
"""

from __future__ import annotations

import itertools
from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind

__all__ = ["DisabilityBand", "DisabilityExtension"]


class DisabilityBand(BaseModel):
    """The days a disability adds to the comporto from a seniority.

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            band applies.
        extra_days: Days added to the comporto reached, counted as the
            comporto is: calendar days, or working days with
            ``SicknessCumulation.working_days``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    extra_days: int = Field(ge=1)


class DisabilityExtension(BaseModel):
    """The comporto a certified disability extends, and the pay of the days.

    Attributes:
        valid_from: First day a comporto exceeded is extended.
        bands: Days added by seniority on the day, the first from 0 months.
        rate: Integration target of the added days, a share of the normal
            pay.
        protected_days: Absolute maximum of protected days when a certified
            episode, rather than a worker's status alone, qualifies.
        paid_days: Last day of employer integration within protected_days.
        episode_kinds: Certified diagnoses that qualify for the same extension.
        provenance: The clause, when it is not that of the sickness rules.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    bands: tuple[DisabilityBand, ...] = Field(min_length=1)
    rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    protected_days: int | None = Field(default=None, ge=1)
    paid_days: int | None = Field(default=None, ge=1)
    episode_kinds: frozenset[SeriousIllnessKind] = frozenset()
    provenance: RuleProvenance | None = None

    def covers_episode(self, kind: SeriousIllnessKind | None) -> bool:
        """Check eligibility independent of disability status.

        Returns:
            True when the documented diagnosis qualifies for the extension.
        """
        return kind in self.episode_kinds

    @model_validator(mode="after")
    def _increasing(self) -> Self:
        if (self.protected_days is None) != (self.paid_days is None) or (
            self.paid_days is not None
            and self.protected_days is not None
            and self.paid_days > self.protected_days
        ):
            msg = "paid days must not exceed protected days"
            raise ValueError(msg)
        starts = [b.seniority_months_from for b in self.bands]
        if starts[0] != 0 or any(b <= a for a, b in itertools.pairwise(starts)):
            msg = f"disability bands must start at 0 months and increase; got {starts}"
            raise ValueError(msg)
        return self

    def scaled(self, rate: Decimal) -> Self:
        """Return the extension with its days times ``rate``.

        Returns:
            The whole part of the days of each band, at least one.
        """
        return self.model_copy(
            update={
                "bands": tuple(
                    b.model_copy(
                        update={"extra_days": max(int(b.extra_days * rate), 1)}
                    )
                    for b in self.bands
                )
            }
        )

    def extra_days(self, months: int, day: date) -> int:
        """Return the days added to a comporto exceeded on ``day``.

        Returns:
            The days of the last band ``months`` reaches; zero before
            ``valid_from``.
        """
        if day < self.valid_from:
            return 0
        return [b for b in self.bands if b.seniority_months_from <= months][
            -1
        ].extra_days

    def protected_on(self, day: date, *, certified: bool) -> int:
        """Return the days a certified episode keeps the job for on ``day``.

        Returns:
            ``protected_days``; zero without them, for an episode not
            ``certified`` and before ``valid_from``.
        """
        if not certified or day < self.valid_from:
            return 0
        return self.protected_days or 0

    def certified_share(self, count: int, ordinary: int) -> Decimal | None:
        """Return the integration target of a day of a certified episode.

        Args:
            count: Number of the day among those the comporto counts.
            ordinary: Last day of the ordinary comporto.

        Returns:
            ``rate`` to the last paid day, zero to the last protected one;
            ``None`` for a day the ordinary comporto covers or past both.
        """
        if self.paid_days is None or self.protected_days is None:
            return None
        if not ordinary < count <= self.protected_days:
            return None
        return self.rate if count <= self.paid_days else Decimal(0)
