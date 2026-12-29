"""The sum a damage charges the worker and the facts it lacks."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.personal_withholding.damage.inputs import DamagedThing

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.personal_withholding.damage.inputs import DamageClaim
    from italian_payroll_engine.personal_withholding.damage.models import DamageCharge

__all__ = ["charged", "unknown_facts"]


def charged(rule: DamageCharge, claim: DamageClaim, damage: Decimal) -> Decimal:
    """Return what the worker is charged for ``damage``.

    The clause charges "l'importo inferiore tra danno e franchigia
    assicurativa": the shares and the limits are read on that lower amount.

    Returns:
        The whole of it with intent or gross fault; else the share of the
        first damages of the year of a light vehicle, or the measure of the
        thing damaged, the general one when it is not known.  A small damage
        the worker signed for is charged its share at most.
    """
    amount = damage if claim.excess is None else min(damage, claim.excess)
    limited = _limited(rule, claim, amount)
    if claim.acknowledged and damage < rule.acknowledged_below:
        return min(limited, money(amount * rule.acknowledged_share))
    return limited


def _limited(rule: DamageCharge, claim: DamageClaim, amount: Decimal) -> Decimal:
    if claim.gross_fault:
        return amount
    number = claim.event_in_year
    shares = rule.light_vehicle_shares
    if (
        claim.thing is DamagedThing.LIGHT_VEHICLE
        and number is not None
        and number <= len(shares)
    ):
        return money(amount * shares[number - 1])
    heavy = claim.thing is DamagedThing.HEAVY_VEHICLE
    return money((rule.heavy_vehicle if heavy else rule.general).charge(amount))


def unknown_facts(rule: DamageCharge, claim: DamageClaim) -> tuple[str, ...]:
    """Return the facts of ``claim`` the charge depends on and it leaves out.

    Returns:
        The names of its fields, none with intent or gross fault.
    """
    if claim.gross_fault:
        return ()
    light = claim.thing is DamagedThing.LIGHT_VEHICLE and rule.light_vehicle_shares
    unknown = {
        "gross_fault": claim.gross_fault is None,
        "thing": claim.thing is None,
        "event_in_year": bool(light) and claim.event_in_year is None,
    }
    return tuple(name for name, missing in unknown.items() if missing)
