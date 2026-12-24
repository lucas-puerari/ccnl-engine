"""The pay of the waiting days of a work injury, and the pay it is measured on.

Logistica, cooperative section art. 63 B c. 5 (p. 101): from the day after the
injury the employer reaches "per il primo giorno [...] il 100% della
retribuzione giornaliera di cui all'art. 61 del CCNL comma 1 punti 1, 2, 3, 4
e 6", "dal 2 al 4 giorno [...] il 90%", "dal 5° giorno [...] il 100%".
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from itertools import groupby
from typing import TYPE_CHECKING

from ccnl_engine.sickness.base.normal.rules import normal_share
from ccnl_engine.sickness.owed.rules import share_without

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.injury_models import (
        InjuryIntegrationBand,
        InjuryRules,
    )
    from ccnl_engine.absence.insured.rules import MonthPay

__all__ = ["on_injury_base", "waiting_pay"]

_ZERO = Decimal(0)


def _lowered_after(
    bands: tuple[InjuryIntegrationBand, ...], share: Decimal, days: int
) -> tuple[InjuryIntegrationBand, ...]:
    """Return ``bands`` with their rates lowered to ``share`` after ``days``.

    Returns:
        The bands that start within the ``days`` as they are, the last of
        them lowered from the day after, and the later ones lowered.
    """
    whole = [b for b in bands if b.day_from is not None and b.day_from <= days]
    later = [
        b.model_copy(update={"rate": b.rate * share}) for b in bands if b not in whole
    ]
    if whole and all(b.day_from != days + 1 for b in later):
        after = {"day_from": days + 1, "rate": whole[-1].rate * share}
        later.insert(0, whole[-1].model_copy(update=after))
    return (*whole, *later)


def on_injury_base(rules: InjuryRules, pay: MonthPay | None) -> InjuryRules:
    """Return ``rules`` with the rates on the pay the clause measures.

    Returns:
        ``rules``, or a copy whose rates are lowered to the share of the normal
        pay in the monthly pay, for a ``normal_pay`` rule, or to that of the
        elements it does not leave out, after its ``excluded_after_days``.
    """
    if pay is None or not (rules.normal_pay or rules.excluded):
        return rules
    share = (
        normal_share(pay.chain)
        if rules.normal_pay
        else share_without(pay.chain, rules.excluded)
    )
    if rules.excluded_after_days:
        bands = _lowered_after(
            rules.integration_bands, share, rules.excluded_after_days
        )
        return rules.model_copy(update={"integration_bands": bands})
    carenza = rules.carenza_rate
    if rules.excluded and carenza is not None:
        carenza *= share
    return rules.model_copy(
        update={
            "carenza_rate": carenza,
            "waiting_shares": tuple(s * share for s in rules.waiting_shares),
            "integration_bands": tuple(
                b.model_copy(update={"rate": b.rate * share})
                for b in rules.integration_bands
            ),
        }
    )


def waiting_pay(
    rules: InjuryRules | None,
    statutory: Decimal,
    pay: MonthPay,
    injury_on: date,
    span: tuple[date, date],
) -> Decimal:
    """Return what the employer pays for the waiting days of ``span``.

    Args:
        rules: The CCNL treatment, ``None`` for the law alone.
        statutory: The share of the law, the least of every day.
        pay: The pay of the month.
        injury_on: Day of the injury.
        span: First and last waiting day in the month; empty when reversed.

    Returns:
        The share of each day on its pay, not rounded.
    """
    shares = () if rules is None else rules.waiting_shares
    if not shares:
        agreed = None if rules is None else rules.carenza_rate
        return max(agreed or statutory, statutory) * pay.owed(*span)
    days = [
        span[0] + timedelta(days=step) for step in range((span[1] - span[0]).days + 1)
    ]

    def share_of(day: date) -> Decimal:
        return shares[min((day - injury_on).days, len(shares)) - 1]

    total = _ZERO
    for share, same in groupby(days, key=share_of):
        held = list(same)
        total += max(share, statutory) * pay.owed(held[0], held[-1])
    return total
