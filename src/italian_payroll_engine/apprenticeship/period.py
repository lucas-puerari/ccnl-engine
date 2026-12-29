"""The period of an apprenticeship track an apprentice is paid by."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import MissingRequiredFactError, OutOfScopeError

if TYPE_CHECKING:
    from collections.abc import Sequence

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.apprenticeship.models import ApprenticeshipTrack
    from italian_payroll_engine.compensation.element.types import MonthPeriod
    from italian_payroll_engine.employment.inputs import Apprentice

__all__ = ["_find_period_index", "period_index"]


def _find_period_index(periods: Sequence[MonthPeriod], months_elapsed: int) -> int:
    for i, period in enumerate(periods):
        if period.months_from <= months_elapsed and (
            period.months_until is None or months_elapsed < period.months_until
        ):
            return i
    msg = f"no apprenticeship period covers months_elapsed={months_elapsed}"
    remediation = "Verify that months_elapsed is within the range covered by the track."
    raise OutOfScopeError(
        msg,
        reason="no_period",
        feature="apprenticeship",
        remediation=remediation,
    )


def _scaled(track: ApprenticeshipTrack, months: int, term: int, programme: int) -> int:
    """Return the month of ``track`` that ``months`` of ``programme`` are in.

    Returns:
        The months elapsed measured on ``term``; with ``midpoint_month_second``
        the last month the running one reaches, so that the month a period
        starts within is paid at that period (Chimica art. 3 A 7: "trascorsi
        due terzi della durata del contratto").
    """
    if getattr(track, "midpoint_month_second", False):
        return ((months + 1) * term - 1) // programme
    return months * term // programme


def period_index(ccnl: CCNL, track: ApprenticeshipTrack, apprentice: Apprentice) -> int:
    """Return the period of ``track`` the apprentice is in.

    A track whose periods name the half of the programme (Ortofrutticoli
    art. 42: "per la prima metà del periodo e [...] per la seconda metà")
    reads the half from ``Apprentice.programme_months``, the month of the
    midpoint of an odd programme in the half the track says; any other track
    reads the months elapsed, scaled to its printed ``term_months`` when
    the contract states a programme of another length.  An apprentice found
    fit (``valuation_passed``) is in the second period from the month the
    track sets for the valuation (``valuation_months``).

    Returns:
        The index of the period.

    Raises:
        MissingRequiredFactError: When the track is by halves and the
            length of the programme is not stated.
    """
    halves = [getattr(p, "half", None) for p in track.periods]
    if all(h is None for h in halves):
        months = apprentice.months_elapsed
        term = getattr(track, "term_months", None)
        if term is not None and apprentice.programme_months is not None:
            months = _scaled(track, months, term, apprentice.programme_months)
        position = _find_period_index(
            track.periods,  # type: ignore[arg-type]
            months,
        )
        valuation = getattr(track, "valuation_months", None)
        if valuation is None or not apprentice.valuation_passed or months < valuation:
            return position
        return max(position, 1)
    length = apprentice.programme_months
    if length is None:
        msg = (
            f"the apprenticeship of '{ccnl.meta.ccnl_id}' is paid by the half of "
            "the programme: state Apprentice.programme_months"
        )
        raise MissingRequiredFactError(
            msg,
            feature="apprenticeship",
            ruleset=ccnl.meta.ccnl_id,
            remediation="State Apprentice.programme_months.",
        )
    elapsed = apprentice.months_elapsed
    if getattr(track, "midpoint_month_second", False):
        # The month that holds the midpoint goes to the second half.
        first = 2 * (elapsed + 1) <= length
    else:
        first = 2 * elapsed < length
    return halves.index(1 if first else 2)
