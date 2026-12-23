"""The TFR value of the band of a supplement the caller prices."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.working_time.hourly.validators import Unstated
from ccnl_engine.working_time.supplement.bands import band_for
from ccnl_engine.working_time.supplement.policies import work_of

if TYPE_CHECKING:
    from ccnl_engine.working_time.hourly.policies import HourlyTerms
    from ccnl_engine.working_time.supplement.policies import SupplementEvent
    from ccnl_engine.working_time.tfr.models import SupplementTfr

__all__ = ["stated_band_tfr"]


def stated_band_tfr(event: SupplementEvent, terms: HourlyTerms) -> SupplementTfr | None:
    """Return what the band of an event paid at the caller's amount says of the TFR.

    Returns:
        ``SupplementBand.tfr`` of the band of the work; ``None`` when no band
        can be chosen or it says nothing.
    """
    work = work_of(event)
    if work is None:
        return None
    found = band_for(terms, work, event.event_date, getattr(event, "service", None))
    return None if isinstance(found, str | Unstated) else found[0].tfr
