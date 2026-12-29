"""The INPS daily base of a sickness episode and the INPS share of its days.

The *retribuzione media globale giornaliera* (RMGG) is the pay of the month
before the illness and the monthly share of the recurring payments outside
it (INPS circ. 134368 A.G.O. 14 of 28 January 1981, point 11):

- impiegato (point 11.2): the sum divided by 30; when the month was not
  worked in full, the pay divided by its days worked or paid, Sundays and
  paid holidays included, plus the share of a whole month divided by 30;
- operaio (point 11.3): the pay divided by the days worked or paid in the
  month, plus the monthly share divided by 25.

The monthly share is a twelfth of the additional months of the CCNL on the
pay of a whole month (circ. 55/2024 Allegato 1: the *retribuzione teorica*
times the number of monthly payments) and of the other recurring payments
of the year.  INPS pays its share on the days of :func:`indemnified_days`:
the weekdays of an operaio, every day but the holidays on a Sunday of an
impiegato.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import (
    InpsSicknessBase,
    SpettacoloSicknessBase,
)
from italian_payroll_engine.sickness.base.models import DailyBaseKind

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = [
    "contributions_base",
    "daily_base",
    "episode_daily_base",
    "extra_payments",
    "indemnified_days",
    "share_divisor",
    "stated_base",
    "weekdays_only",
]

_MONTHS = Decimal(12)
#: Divisor of an impiegato's month (point 11.2 letter c).
_CALENDAR_DIVISOR = Decimal(30)
#: Divisor of an operaio's monthly share of recurring payments (point 11.3 e).
_OPERAIO_SHARE_DIVISOR = Decimal(25)
_SUNDAY = 7


def share_divisor(category: WorkerCategory | None) -> Decimal:
    """Return what the monthly share of the recurring payments is divided by.

    Returns:
        ``25`` for an operaio, ``30`` for an impiegato.
    """
    operaio = category is WorkerCategory.OPERAIO
    return _OPERAIO_SHARE_DIVISOR if operaio else _CALENDAR_DIVISOR


def daily_base(
    base: InpsSicknessBase,
    category: WorkerCategory | None,
    monthly_payments: Decimal,
) -> Decimal | None:
    """Return the RMGG of an episode, unrounded.

    Args:
        base: The pay of the month before the illness.
        category: Category of the worker; an operaio divides by the days.
        monthly_payments: Monthly payments of a year under the CCNL in that
            month, the additional months included (``13`` for a 13th).

    Returns:
        The daily base; ``None`` when it cannot be told: an unknown
        category, an operaio whose days are not stated, or an impiegato of
        a month not worked in full without the pay of a whole month.
    """
    if category is None:
        return None
    extra = max(monthly_payments - _MONTHS, Decimal(0))
    whole = base.theoretical_pay if base.full_month_pay is None else base.full_month_pay
    share = (whole * extra + base.recurring_annual) / _MONTHS
    days = base.paid_days
    if category is WorkerCategory.OPERAIO:
        if days is None:
            return None
        return base.theoretical_pay / days + share / share_divisor(category)
    if days is None:
        return (base.theoretical_pay + share) / _CALENDAR_DIVISOR
    if base.full_month_pay is None:
        return None
    return base.theoretical_pay / days + share / _CALENDAR_DIVISOR


def stated_base(
    episode: SicknessEpisode, terms: SicknessTerms
) -> tuple[InpsSicknessBase | SpettacoloSicknessBase, date] | None:
    """Return the base an episode reads and the first day of its illness.

    A relapse without a base of its own takes that of the episode it
    continues, as INPS pays the relapse as the same event.

    Returns:
        The stated base and the first day of the episode that states it;
        ``None`` when no episode of the chain states one.
    """
    episodes: dict[str | None, SicknessEpisode] = {
        e.episode_id: e for e in terms.history.episodes
    }
    current: SicknessEpisode | None = episode
    seen: set[str] = set()
    while current is not None and current.episode_id not in seen:
        if current.inps_base is not None:
            return current.inps_base, current.started_on
        seen.add(current.episode_id)
        current = episodes.get(current.relapse_of)
    return None


def contributions_base(
    base: SpettacoloSicknessBase, ceiling: Decimal | None
) -> Decimal:
    """Return the RMGG of the last daily contributions, unrounded.

    Args:
        base: The pay of the last daily contributions and their number.
        ceiling: Most a fixed-term worker's base reaches, ``None`` for
            another worker.

    Returns:
        The pay over the contributions, at most ``ceiling``.
    """
    rmgg = base.pay / base.contributions
    return rmgg if ceiling is None else min(rmgg, ceiling)


def _payments_before(terms: SicknessTerms, started_on: date) -> Decimal | None:
    """Return the monthly payments a year in the month before an illness.

    Returns:
        Those of the CCNL on its last day; ``None`` when not known.
    """
    if terms.monthly_payments is None:
        return None
    month_before = started_on.replace(day=1) - timedelta(days=1)
    period = terms.monthly_payments.period_at(month_before)
    return None if period is None else period.value


def extra_payments(episode: SicknessEpisode, terms: SicknessTerms) -> Decimal:
    """Return the extra months a year in the daily base of ``episode``.

    Returns:
        The monthly payments above twelve; zero when not known.
    """
    stated = stated_base(episode, terms)
    payments = None if stated is None else _payments_before(terms, stated[1])
    return Decimal(0) if payments is None else max(payments - _MONTHS, Decimal(0))


def episode_daily_base(
    episode: SicknessEpisode, terms: SicknessTerms
) -> Decimal | None:
    """Return the RMGG the INPS share of ``episode`` is computed on.

    Under the general rule the monthly payments are those of the CCNL on
    the last day of the month before the illness; a regime of the last
    daily contributions averages their pay, capped for a fixed-term worker.

    Returns:
        The daily base; ``None`` without a stated base of the kind the
        regime reads, or when :func:`daily_base` cannot tell it.
    """
    stated = stated_base(episode, terms)
    regime = terms.daily_base
    if stated is None:
        return None
    base, started_on = stated
    if regime is not None and regime.kind is DailyBaseKind.LAST_CONTRIBUTIONS:
        if not isinstance(base, SpettacoloSicknessBase):
            return None
        ceiling = regime.fixed_term_ceiling if terms.fixed_term else None
        return contributions_base(base, ceiling)
    payments = _payments_before(terms, started_on)
    if not isinstance(base, InpsSicknessBase) or payments is None:
        return None
    return daily_base(base, terms.category, payments)


def weekdays_only(terms: SicknessTerms) -> bool:
    """Return whether INPS pays only the weekdays of the sick days.

    An operaio is paid the weekdays, the Saturday of a short week included,
    not the Sundays and the national holidays (INPS circ. 134368/1981 point
    7.2.1: "le giornate feriali comprese nel periodo di malattia [...] con
    esclusione, quindi, delle domeniche"); an impiegato, and a lavoratore dello
    spettacolo, every day but the holidays falling on a Sunday (point 7.2.2;
    circ. 132/2021 par. 2.3).  INPS publishes the circular without the annex
    that holds these points: they are read on the reproduction of proia.it.
    The points name the Sunday and no other weekly rest, so the days are the
    same for a worker who rests on another day.

    Returns:
        ``True`` for an operaio under the general base.
    """
    regime = terms.daily_base
    general = regime is None or regime.kind is DailyBaseKind.MONTH_BEFORE
    return general and terms.category is WorkerCategory.OPERAIO


def indemnified_days(
    first: date, last: date, holidays: frozenset[date], *, weekdays: bool
) -> int:
    """Return the days from ``first`` to ``last`` INPS pays.

    Args:
        first: First sick day.
        last: Last sick day.
        holidays: National holidays of the years the days fall in.
        weekdays: Whether only the weekdays are paid (an operaio).

    Returns:
        Every day but the Sundays and the holidays for ``weekdays``; else
        every day but the holidays falling on a Sunday.
    """
    count = 0
    day = first
    while day <= last:
        sunday = day.isoweekday() == _SUNDAY
        holiday = day in holidays
        excluded = (sunday or holiday) if weekdays else (sunday and holiday)
        count += 0 if excluded else 1
        day += timedelta(days=1)
    return count
