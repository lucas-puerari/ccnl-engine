"""The clause that measures what a worker is charged for a damage."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["DamageCharge", "DamageInstalments", "DamageMeasure"]


class DamageInstalments(BaseModel):
    """Monthly limit when the contract leaves the damage amount to the caller.

    Attributes:
        monthly_share: Maximum share of the monthly pay withheld.
        normal_pay: Whether the ceiling uses all normal monthly pay rather than
            the tabular base alone.
        subsectors: Sectors to which the clause applies; empty means all.
        provenance: Signed source of the limit.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    monthly_share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    normal_pay: bool = False
    subsectors: tuple[str, ...] = ()
    provenance: RuleProvenance


class DamageMeasure(BaseModel):
    """The charge of a damage without intent or gross fault.

    Attributes:
        whole_up_to: Damage charged whole.
        share: Share of a greater one that is charged.
        maximum: The most that is charged.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    whole_up_to: Decimal = Field(gt=Decimal(0))
    share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    maximum: Decimal = Field(gt=Decimal(0))

    def charge(self, damage: Decimal) -> Decimal:
        """Return what is charged of ``damage``.

        Returns:
            The damage up to ``whole_up_to``; past it its share, up to
            ``maximum``.
        """
        if damage <= self.whole_up_to:
            return damage
        return min(damage * self.share, self.maximum)


class DamageCharge(BaseModel):
    """What a CCNL charges the worker for a damage, and how it is withheld.

    Logistica art. 32 B c. 2 (p. 50): 75% of a damage over 1,000 EUR, up to
    5,000; over 3,000 and up to 15,000 for a vehicle over 35 q; of a vehicle
    up to 35 q the first damage of the year is not charged and the second is
    at 65%; "rate mensili [...] la cui somma non dovrà superare 1/5 della
    retribuzione base lorda mensile".

    Attributes:
        general: The measure of the damages.
        heavy_vehicle: That of the vehicles over 35 q.
        light_vehicle_shares: Share of the damage charged for the first
            damages of the year to a vehicle up to 35 q, in order.
        acknowledged_below: Damage below which a worker who signs for it is
            charged ``acknowledged_share`` (art. 32 B c. 13, p. 51: 75% under
            1,000 EUR).
        acknowledged_share: That share.
        monthly_share: Share of the monthly base salary the instalments of a
            month reach together.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    general: DamageMeasure
    heavy_vehicle: DamageMeasure
    light_vehicle_shares: tuple[Decimal, ...] = ()
    acknowledged_below: Decimal = Field(default=Decimal(0), ge=Decimal(0))
    acknowledged_share: Decimal = Field(
        default=Decimal(1), gt=Decimal(0), le=Decimal(1)
    )
    monthly_share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    provenance: RuleProvenance
