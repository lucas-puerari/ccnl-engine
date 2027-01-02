"""Episode-length retroactive pay and certified-disability comporto."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.sickness.comporto.models import ComportoWindow
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode


def serious_window(
    window: ComportoWindow | None, serious: bool | None, days: int | None
) -> ComportoWindow | None:
    """Extend a rolling window for a documented serious illness.

    Returns:
        The extended window when applicable, otherwise the original one.
    """
    if window is None or not serious or days is None:
        return window
    return window.model_copy(update={"comporto_days": max(window.comporto_days, days)})


def serious_limit(ordinary: int, serious: bool | None, days: int | None) -> int:
    """Extend a single-illness limit for a documented serious illness.

    Returns:
        The greater of the ordinary and qualifying limits, or the ordinary one.
    """
    return max(ordinary, days) if serious and days is not None else ordinary


def disability_window(
    window: ComportoWindow | None, disabled: bool | None, days: int | None
) -> ComportoWindow | None:
    """Return the explicitly extended window of a certified disabled worker.

    Returns:
        The extended window if applicable, otherwise the ordinary window.
    """
    if window is None or not disabled or days is None:
        return window
    return window.model_copy(update={"comporto_days": days})


def disability_limit(ordinary: int, disabled: bool | None, days: int | None) -> int:
    """Return the single-illness limit with a certified disability.

    Returns:
        The extended days if applicable, otherwise the ordinary limit.
    """
    return days if disabled and days is not None else ordinary


def disability_days(
    rules: SicknessRules, months: int, started_on: date, ordinary: int
) -> int | None:
    """Return the comporto of a certified disabled worker.

    Args:
        rules: The sickness rules of the worker.
        months: Completed months of seniority on the first day of the illness.
        started_on: First day of the illness.
        ordinary: Comporto of the other workers.

    Returns:
        The one number of days of the CCNL, else ``ordinary`` with the days its
        extension adds to each comporto (Tessile-moda artigianato art. 98: 90
        more than the nine or the twelve months); ``None`` without either.  An
        extension by episode, with ``protected_days``, adds none here.
    """
    rule = rules.disability_extension
    if rule is None or rule.protected_days is not None:
        return rules.disabled_comporto_days
    return ordinary + rule.extra_days(months, started_on)


def short_band_gross(
    gross_basis: bool, matches: bool, retroactive: bool, rate: Decimal
) -> bool:
    """Keep a retroactively full-pay day on the net basis.

    Returns:
        Whether the reduced-pay band is of gross pay.
    """
    return gross_basis and matches and not (retroactive and rate == Decimal(1))


def full_from_first_day(
    rules: SicknessRules, episode: SicknessEpisode, index: int, day: CcnlDay
) -> CcnlDay:
    """Pay from day one when the documented illness exceeds its threshold.

    Returns:
        The full-pay day within the threshold, otherwise the original day.
    """
    threshold = rules.full_from_first_day_over
    if (
        threshold is None
        or episode.days <= threshold
        or day.beyond_comporto
        or (
            rules.full_from_first_day_until is not None
            and index > rules.full_from_first_day_until
        )
    ):
        return day
    return replace(day, rate=Decimal(1), carenza_rate=Decimal(1))
