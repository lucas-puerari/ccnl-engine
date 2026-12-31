"""The pay of the waiting days of a work injury, and the pay it is measured on.

Logistica, cooperative section art. 63 B c. 5 (p. 101): from the day after the
injury the employer reaches "per il primo giorno [...] il 100% della
retribuzione giornaliera di cui all'art. 61 del CCNL comma 1 punti 1, 2, 3, 4
e 6", "dal 2 al 4 giorno [...] il 90%", "dal 5° giorno [...] il 100%".

READING, a part time agreed on some days of the week: a waiting day without
work due, paid less than whole, is neither taken off nor paid, as in the
sickness (:mod:`~italian_payroll_engine.sickness.term.pattern.rules`).  D.P.R. 1124/1965
art. 73 owes the 60% "altresì, per le giornate Festive": the monthly pay, not
touched, already holds that day at more than the 60%, as it does the Sunday.
Other readings, FIPE level 3, Monday to Wednesday, hurt on a Wednesday: the day
taken off and paid 60%, 50.83 lost with no day of work missed; the 60% on top of
the whole month, 76.25 more.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from itertools import groupby
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.part_time.week.rules import inferred_days
from italian_payroll_engine.sickness.base.normal.rules import normal_share
from italian_payroll_engine.sickness.owed.rules import share_without

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.injury.models import (
        InjuryIntegrationBand,
        InjuryRules,
    )
    from italian_payroll_engine.absence.insured.rules import MonthPay

__all__ = [
    "on_injury_base",
    "unpaid_week_days",
    "waiting_days_off",
    "waiting_pay",
]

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
    if pay is None or not (rules.normal_pay or rules.excluded or rules.base_pay_only):
        return rules
    if rules.base_pay_only:
        share = pay.chain.base / pay.monthly if pay.monthly else Decimal(1)
    elif rules.normal_pay:
        share = normal_share(pay.chain)
    else:
        share = share_without(pay.chain, rules.excluded)
    if rules.excluded_after_days:
        bands = _lowered_after(
            rules.integration_bands, share, rules.excluded_after_days
        )
        return rules.model_copy(update={"integration_bands": bands})
    carenza = rules.carenza_rate
    if (rules.excluded or rules.base_pay_only) and carenza is not None:
        carenza *= share
    return rules.model_copy(
        update={
            "carenza_rate": carenza,
            "integration_rate": (
                None
                if rules.integration_rate is None
                else rules.integration_rate * share
            ),
            "waiting_shares": tuple(s * share for s in rules.waiting_shares),
            "integration_bands": tuple(
                b.model_copy(update={"rate": b.rate * share})
                for b in rules.integration_bands
            ),
        }
    )


def _share_on(
    rules: InjuryRules | None, statutory: Decimal, injury_on: date, day: date
) -> Decimal:
    """Return the share of its pay the waiting ``day`` is paid.

    Returns:
        That of the CCNL for the day, never below the ``statutory`` one.
    """
    if rules is None:
        return statutory
    shares = rules.waiting_shares
    if not shares:
        return max(rules.carenza_rate or statutory, statutory)
    return max(shares[min((day - injury_on).days, len(shares)) - 1], statutory)


def _days(span: tuple[date, date]) -> list[date]:
    return [span[0] + timedelta(days=n) for n in range((span[1] - span[0]).days + 1)]


def waiting_days_off(
    rules: InjuryRules | None,
    statutory: Decimal,
    pay: MonthPay,
    injury_on: date,
    span: tuple[date, date],
    holidays: frozenset[date],
) -> frozenset[date]:
    """Return the waiting days neither taken off nor paid.

    Args:
        rules: The CCNL treatment, ``None`` for the law alone.
        statutory: The share of the law, the least of every day.
        pay: The pay of the month, whose quota has the days off of the week.
        injury_on: Day of the injury.
        span: First and last waiting day in the month; empty when reversed.
        holidays: Holidays the CCNL brings to its own target.

    Returns:
        The days off paid less than whole that are none of ``holidays``.
    """
    return frozenset(
        day
        for day in _days(span)
        if day.weekday() in pay.quota.days_off
        and day not in holidays
        and _share_on(rules, statutory, injury_on, day) < 1
    )


def unpaid_week_days(
    rules: InjuryRules | None,
    statutory: Decimal,
    pay: MonthPay,
    injury_on: date,
    span: tuple[date, date],
) -> frozenset[date]:
    """Return the days a part-paid waiting day does not take off with it.

    Returns:
        The days that complete the week of the waiting days paid less than
        whole; empty outside the rule of the equivalent week.
    """
    return frozenset().union(
        *(
            inferred_days(pay.quota.ordinary_days, day, day)
            for day in _days(span)
            if _share_on(rules, statutory, injury_on, day) < 1
        )
    )


def waiting_pay(
    rules: InjuryRules | None,
    statutory: Decimal,
    pay: MonthPay,
    injury_on: date,
    span: tuple[date, date],
    off: frozenset[date] = frozenset(),
    *,
    adjustment: Decimal = _ZERO,
) -> Decimal:
    """Return what the employer pays for the waiting days of ``span``.

    Args:
        rules: The CCNL treatment, ``None`` for the law alone.
        statutory: The share of the law, the least of every day.
        pay: The pay of the month.
        injury_on: Day of the injury.
        span: First and last waiting day in the month; empty when reversed.
        off: Reported and equivalent waiting days that are not paid.
        adjustment: Closing deduction difference when only waiting days remain.

    Returns:
        The share of each day on its pay, not rounded.
    """
    total = _ZERO
    for share, same in groupby(
        _days(span), key=lambda day: _share_on(rules, statutory, injury_on, day)
    ):
        held = list(same)
        quota = pay.owed(held[0], held[-1], off, equivalent=share == 1)
        total += share * (quota + (adjustment if held[-1] == span[1] else _ZERO))
    return total
