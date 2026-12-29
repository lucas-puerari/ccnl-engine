"""The hour of a worker who rotates, in the week of the third shift.

Area comunicazione: "l'orario per il 3° turno è di 36 ore settimanali a parità di
retribuzione" (art. 25), and "in caso di orario settimanale di 36 ore la retribuzione
oraria si ottiene dividendo la retribuzione mensile per 156" (arts. 60 and 65).  Who is
always on that shift states ``Employment.full_time_weekly_hours``; who rotates has it in
some weeks alone, which each event of overtime, holiday or night work states with
``third_shift_week``.  The divisor is that of the band that pays the shift.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.results import TimeWorkEvent
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

__all__ = ["SHIFT_WEEK_UNKNOWN", "shift_week_notices", "shift_week_terms"]

SHIFT_WEEK_UNKNOWN = "third_shift_week_unknown"

_FEATURES: dict[type, str] = {
    OvertimeEvent: "overtime",
    HolidayWorkEvent: "holiday_work",
    NightShiftEvent: "night_work",
}


def _shift_band(terms: HourlyTerms) -> SupplementBand | None:
    """Return the band of the shift whose week has an hour of its own.

    Returns:
        The first band paid by the hour over a divisor of its own, else ``None``.
    """
    bands = () if terms.supplements is None else terms.supplements.supplement_bands
    return next((b for b in bands if b.shift_divisor and not b.per_shift), None)


def shift_week_terms(event: TimeWorkEvent, terms: HourlyTerms) -> HourlyTerms:
    """Return the terms ``event`` is priced with.

    Returns:
        ``terms`` with the hourly divisor of the shift when the event states its
        week, else unchanged.

    Raises:
        InvalidInputError: When the event states it and the CCNL has no such hour.
    """
    if not getattr(event, "third_shift_week", None):
        return terms
    band = _shift_band(terms)
    if band is None:
        msg = (
            f"third_shift_week is True, but the CCNL ({terms.ruleset}) sets no hour "
            "of its own for the week of a shift"
        )
        field = f"{type(event).__name__}.third_shift_week"
        raise InvalidInputError(msg, field=field, feature=_FEATURES[type(event)])
    ccnl = present(terms.ccnl)
    divisor = ccnl.parameters.hourly_divisor
    update = {
        "value": Decimal(present(band.shift_divisor)),
        "provenance": band.provenance,
    }
    periods = tuple(p.model_copy(update=update) for p in divisor.periods)
    parameters = ccnl.parameters.model_copy(
        update={"hourly_divisor": divisor.model_copy(update={"periods": periods})}
    )
    return replace(terms, ccnl=ccnl.model_copy(update={"parameters": parameters}))


def _asks_the_week(event: TimeWorkEvent) -> bool:
    """Return whether the week changes the pay of ``event`` and is not stated.

    Returns:
        ``False`` for a worker stated off shifts, hours banked for a rest, a value
        of the caller, or an event of another work.
    """
    off_shifts = getattr(event, "in_periodic_shift", None) is False
    if type(event) not in _FEATURES or off_shifts or getattr(event, "banked", False):
        return False
    priced = (
        getattr(event, "hourly_rate", None),
        getattr(event, "supplement_amount", None),
    )
    stated = getattr(event, "third_shift_week", None) is not None
    return not stated and priced == (None, None)


def shift_week_notices(
    event: TimeWorkEvent, terms: HourlyTerms
) -> tuple[CalculationIssue, ...]:
    """Return the notice of an hour whose week may be that of the third shift.

    Returns:
        A provisional, non-blocking issue when the CCNL has another hour for that
        week, not already the hour of the worker, and the event does not say.
    """
    band = _shift_band(terms)
    if band is None or not _asks_the_week(event):
        return ()
    period = present(terms.ccnl).parameters.hourly_divisor.period_at(event.event_date)
    if period is None or period.value == band.shift_divisor:
        return ()
    name = type(event).__name__
    return (
        CalculationIssue(
            SHIFT_WEEK_UNKNOWN,
            f"{name} on {event.event_date.isoformat()} paid on the month over "
            f"{period.value}: a worker who rotates has the month over "
            f"{band.shift_divisor} in the week of the third shift; state "
            f"{name}.third_shift_week",
            CalculationStatus.PROVISIONAL,
            source=band.provenance.location,
            fact="third_shift_week",
            capability=_FEATURES[type(event)],
            blocks=False,
        ),
    )
