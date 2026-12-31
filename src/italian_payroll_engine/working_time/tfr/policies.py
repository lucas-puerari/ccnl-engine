"""The band of a supplement the caller prices, and the terms the TFR counts."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.working_time.hourly.validators import Unstated
from italian_payroll_engine.working_time.supplement.bands.rules import band_for
from italian_payroll_engine.working_time.supplement.policies import work_of

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.supplement.models import SupplementBand
    from italian_payroll_engine.working_time.supplement.policies import SupplementEvent

__all__ = ["in_tfr_terms", "stated_band"]


def in_tfr_terms(terms: HourlyTerms) -> HourlyTerms:
    """Return ``terms`` without the individual elements the TFR leaves out.

    Returns:
        The same terms when the worker has none.
    """
    if terms.chain is None:
        return terms
    pay = terms.chain.allowances
    kept = tuple((a, v) for a, v in pay if a.tfr_relevant or not a.individual)
    if len(kept) == len(pay):
        return terms
    return replace(terms, chain=replace(terms.chain, allowances=kept))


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
