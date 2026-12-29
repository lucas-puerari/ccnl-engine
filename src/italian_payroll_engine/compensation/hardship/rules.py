"""The shares a block of hours in hardship is paid, and its hourly base."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
    from italian_payroll_engine.compensation.hardship.models import (
        HardshipAllowances,
        HardshipItem,
    )

__all__ = ["HardshipPart", "hardship_base", "hardship_parts"]

_ZERO = Decimal(0)
_FEATURE = "hardship_allowance"
_CONDITIONS = "HardshipWorkEvent.conditions"
_RATES = "HardshipWorkEvent.local_rates"


@dataclass(frozen=True)
class HardshipPart:
    """One share a block of hours is paid.

    Attributes:
        item: The condition.
        rate: Its share of the hourly base.
        hours: The hours it is paid on.
    """

    item: HardshipItem
    rate: Decimal
    hours: Decimal


def _rate(
    rules: HardshipAllowances,
    item: HardshipItem,
    event: HardshipWorkEvent,
    province: str | None,
) -> Decimal:
    """Return the share of ``item`` for the block of ``event``.

    Returns:
        The territorially set share the event states, the extra column in an
        extra province, else the national one.

    Raises:
        InvalidInputError: When the event states a share for a condition
            with a national rate, or one above the cap.
        MissingRequiredFactError: When a territorially set share or, for a
            condition whose columns differ, the work province is unknown.
    """
    stated = event.local_rates.get(item.code)
    if item.rate is not None:
        if stated is not None:
            msg = f"{item.code} has the rate of the CCNL: state no local rate for it"
            raise InvalidInputError(msg, field=_RATES, feature=_FEATURE)
        extra = item.extra_rate
        if extra is None or extra == item.rate:
            return item.rate
        if province is None:
            msg = (
                f"{item.code} is paid {item.rate} or, in the provinces in "
                f"situazione extra, {extra}: the work province is unknown"
            )
            raise MissingRequiredFactError(
                msg, feature=_FEATURE, remediation="State PeriodFacts.work_province."
            )
        return extra if province in rules.extra_provinces else item.rate
    if stated is None:
        msg = f"the territorial organisations set the rate of {item.code}"
        fix = f"State HardshipWorkEvent.local_rates[{item.code!r}]."
        raise MissingRequiredFactError(msg, feature=_FEATURE, remediation=fix)
    if item.local_cap is not None and stated > item.local_cap:
        msg = f"the rate of {item.code} is at most {item.local_cap}"
        raise InvalidInputError(msg, field=_RATES, feature=_FEATURE)
    return stated


def _dive_hours(rules: HardshipAllowances, event: HardshipWorkEvent) -> Decimal:
    """Return the hours a day of dives is paid on.

    Art. 20 D: the whole day "qualora la durata complessiva delle
    immersioni non sia inferiore ad un'ora e mezza", and when the dives
    "siano distribuite nel corso della giornata"; half a day, four hours,
    for "una sola immersione di durata inferiore ad un'ora e mezza".

    Returns:
        ``day_hours``, or half of them for a single short dive.

    Raises:
        MissingRequiredFactError: When the dives or their hours are unknown.
    """
    if event.dives is None or event.dive_hours is None:
        msg = "a day of dives is paid whole or half by its dives and their hours"
        fix = "State HardshipWorkEvent.dives and dive_hours."
        raise MissingRequiredFactError(msg, feature=_FEATURE, remediation=fix)
    if event.dives > 1 or event.dive_hours >= rules.dive_hours:
        return rules.day_hours
    return rules.day_hours / 2


def _rank(pair: tuple[HardshipItem, Decimal]) -> tuple[Decimal, bool]:
    """Return the order of an absorbing share.

    Returns:
        Its rate, then whether it enters the TFR base.
    """
    return pair[1], pair[0].tfr_relevant


def hardship_parts(
    rules: HardshipAllowances, event: HardshipWorkEvent, province: str | None
) -> tuple[HardshipPart, ...]:
    """Return the shares the block of hours of ``event`` is paid.

    The highest share of the conditions that do not cumulate, on a tie
    the one in the TFR base, and each cumulative one on top.  A day of dives is a
    block of its own, paid on its whole or half day.

    Returns:
        The absorbing share, if any, then the cumulative ones.

    Raises:
        InvalidInputError: When a condition is not of the CCNL, or a day of
            dives states another condition.
    """
    items: list[HardshipItem] = []
    for code in event.conditions:
        item = rules.item(code)
        if item is None:
            msg = f"the CCNL has no hardship condition {code!r}"
            raise InvalidInputError(msg, field=_CONDITIONS, feature=_FEATURE)
        items.append(item)
    hours = event.hours
    if any(item.dive_day for item in items):
        if len(items) > 1:
            msg = "a day of dives is an event with that condition alone"
            raise InvalidInputError(msg, field=_CONDITIONS, feature=_FEATURE)
        hours = _dive_hours(rules, event)
    rated = [(item, _rate(rules, item, event, province)) for item in items]
    absorbing = [pair for pair in rated if not pair[0].cumulative]
    best = max(absorbing, key=_rank) if absorbing else None
    chosen = ([best] if best is not None else []) + [
        pair for pair in rated if pair[0].cumulative
    ]
    return tuple(HardshipPart(item, rate, hours) for item, rate in chosen)


def hardship_base(
    rules: HardshipAllowances, chain: MonthlyPayChain, divisor: Decimal, day: date
) -> Decimal:
    """Return the hourly base of the percentages on a full-time ``chain``.

    Returns:
        The base salary, the named allowances and, when the CCNL says so,
        the individual elements, over ``divisor``, plus the hourly rate on
        ``day`` of a named allowance paid by the hour (the provincial
        indennità territoriale di settore).
    """
    named = rules.base_allowances
    monthly = chain.base + sum(
        (
            value
            for allowance, value in chain.allowances
            if allowance.code in named
            or (rules.include_individual and allowance.individual)
        ),
        _ZERO,
    )
    hourly = sum(
        (
            allowance.hourly.value_at(day)
            for allowance, _ in chain.allowances
            if allowance.hourly is not None and allowance.code in named
        ),
        _ZERO,
    )
    return monthly / divisor + hourly
