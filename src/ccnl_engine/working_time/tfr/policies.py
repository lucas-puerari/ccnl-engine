"""The band of a supplement the caller prices."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.working_time.hourly.validators import Unstated
from ccnl_engine.working_time.supplement.bands import band_for
from ccnl_engine.working_time.supplement.policies import work_of

if TYPE_CHECKING:
    from ccnl_engine.working_time.hourly.policies import HourlyTerms
    from ccnl_engine.working_time.supplement.models import SupplementBand
    from ccnl_engine.working_time.supplement.policies import SupplementEvent

__all__ = ["stated_band"]


def stated_band(event: SupplementEvent, terms: HourlyTerms) -> SupplementBand | None:
    """Return the band of the work of an event paid at the caller's amount.

    Returns:
        The band, whose treatment (TFR, tax) the stated amount follows;
        ``None`` when no band can be chosen.
    """
    work = work_of(event)
    if work is None:
        return None
    found = band_for(terms, work, event.event_date, getattr(event, "service", None))
    return None if isinstance(found, str | Unstated) else found[0]
