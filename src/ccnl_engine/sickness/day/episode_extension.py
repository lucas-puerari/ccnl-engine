"""Episode-length retroactive pay and certified-disability comporto."""

from dataclasses import replace
from decimal import Decimal

from ccnl_engine.sickness.comporto.models import ComportoWindow
from ccnl_engine.sickness.cumulation.rules import CcnlDay
from ccnl_engine.sickness.integration.models import SicknessRules
from ccnl_engine.sickness.models import SicknessEpisode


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
