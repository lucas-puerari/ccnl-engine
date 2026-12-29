"""Notices of an overtime band paid on a case no event states.

Metalmeccanico art. 7 pays 50% past two Saturday hours, except to those
"richiest[e] da esigenze di riparazione e manutenzione".  No event states that
case: the tier is paid, the worker-favourable reading, and the run says so.

Terme art. 24 row 9 pays apart the overtime a turnista adds to a night shift
of 8 hours: without the shift of the day the run pays the other row, and asks
for the shift.

Autoscuole art. 42 pays the supplementary premium from the second hour of the
week: a week that starts in the month before may have had its first hour there.

Telecomunicazioni art. 30 has a column for the workers on shifts (night 40% and
not 50%), and Energia arts. 28 and 55 absorb in the yearly pay the weekday
overtime of the "quadri non turnisti" alone: hours paid as those of a worker
not on shifts ask for the turnista status when no one stated it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.models import WorkKind
from italian_payroll_engine.working_time.overtime.band.rules import rate_on
from italian_payroll_engine.working_time.overtime.day.rules import (
    DailyCount,
    shift_known,
)
from italian_payroll_engine.working_time.overtime.week.rules import (
    earlier_hours_unknown,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import OvertimeEvent
    from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
    from italian_payroll_engine.working_time.overtime.policies import OvertimeRate
    from italian_payroll_engine.working_time.overtime.tier.rules import Slice

TIER_EXCEPTION = "overtime_tier_exception_not_checked"
NIGHT_SHIFT_UNKNOWN = "overtime_night_shift_unknown"
WEEK_UNKNOWN = "overtime_supplementary_week_unknown"
SHIFT_STATUS_UNKNOWN = "overtime_shift_status_unknown"


def exception_notices(
    event: OvertimeEvent, rate: OvertimeRate, bands: CCNLOvertimeBands
) -> tuple[CalculationIssue, ...]:
    """Return a notice for each band paid on a case the run does not state.

    Returns:
        One final, non-blocking issue for each slice of ``rate`` at a band
        with an ``exception``, or for its one band when it has no tiers,
        :func:`_night_shift_notice`, :func:`_week_notice` and
        :func:`_shift_status_notice`; none for a
        caller multiplier.
    """
    notices = (
        _night_shift_notice(event, rate, bands)
        + _week_notice(event, rate, bands)
        + _shift_status_notice(event, rate, bands)
    )
    return notices + tuple(
        CalculationIssue(
            TIER_EXCEPTION,
            f"overtime on {event.event_date.isoformat()}: {hours}h paid at "
            f"{1 + supplement} ({band.code}), which the clause does not pay to: "
            f"{band.exception}; pass an explicit multiplier in that case",
            CalculationStatus.FINAL,
            source=None if band.provenance is None else band.provenance.location,
            capability="overtime",
            cause=IssueCause.CONDITION,
            blocks=False,
        )
        for band, supplement, hours in rate.slices or _whole(event, rate)
        if band.exception is not None
    )


def _whole(event: OvertimeEvent, rate: OvertimeRate) -> tuple[Slice, ...]:
    """Return every hour at the one CCNL band of a rate without tiers.

    Returns:
        Its band, supplement and hours; none for a caller multiplier or a
        band paid in EUR per hour.
    """
    band = rate.derived_band
    if band is None or rate.supplement is None:
        return ()
    return ((band, rate.supplement, event.hours),)


def _week_notice(
    event: OvertimeEvent, rate: OvertimeRate, bands: CCNLOvertimeBands
) -> tuple[CalculationIssue, ...]:
    """Return the notice of extra hours whose week began in another run.

    Returns:
        A provisional, non-blocking issue when the first hours of the event
        take the tier before a weekly threshold and an earlier run may have
        paid the first hours of the week.
    """
    later = next(
        (
            band
            for band in bands.bands
            if WorkKind(event.kind.value) in band.applies_to_kinds
            and band.hour_threshold_per_week is not None
            and (
                event.kind
                in {OvertimeKind.SUPPLEMENTARY, OvertimeKind.SUPPLEMENTARY_NIGHT}
                or band.weekly_count is DailyCount.OVERTIME
            )
            and rate_on(band, event.event_date) is not None
        ),
        None,
    )
    if (
        later is None
        or not rate.slices
        or rate.slices[0][0].hour_threshold_per_week is not None
        or not earlier_hours_unknown(event, bands.day)
    ):
        return ()
    return (
        CalculationIssue(
            WEEK_UNKNOWN,
            f"extra hours on {event.event_date.isoformat()}: the week "
            "starts in the month before, and the premium of the CCNL starts "
            f"after {later.hour_threshold_per_week} extra hours of the "
            "week; the hours are counted from those of this run: state "
            "OvertimeEvent.weekly_supplementary_hours_before",
            CalculationStatus.PROVISIONAL,
            source=None if later.provenance is None else later.provenance.location,
            fact="weekly_supplementary_hours_before",
            capability="overtime",
            blocks=False,
        ),
    )


def _night_shift_notice(
    event: OvertimeEvent, rate: OvertimeRate, bands: CCNLOvertimeBands
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a turnista whose shift of the day is not stated.

    Returns:
        A provisional issue for each band of the kind in force that pays the
        overtime added to a night shift; none when the run states a shift of
        the day, for a worker not on shifts or a caller multiplier.
    """
    if not (rate.derived and event.in_periodic_shift) or shift_known(event, bands.day):
        return ()
    kind = WorkKind(event.kind.value)
    return tuple(
        CalculationIssue(
            NIGHT_SHIFT_UNKNOWN,
            f"overtime on {event.event_date.isoformat()} paid at "
            f"{rate.multiplier}: the CCNL pays it {1 + supplement} "
            f"({band.code}) when it follows a night shift of "
            f"{band.after_night_shift} hours; state the shift of the day, or of "
            "the evening before, with a ShiftWorkEvent of its hours and kind",
            CalculationStatus.PROVISIONAL,
            source=None if band.provenance is None else band.provenance.location,
            capability="overtime",
            cause=IssueCause.CONDITION,
        )
        for band in bands.bands
        if band.after_night_shift is not None
        and kind in band.applies_to_kinds
        and (supplement := rate_on(band, event.event_date)) is not None
    )


def _shift_status_notice(
    event: OvertimeEvent, rate: OvertimeRate, bands: CCNLOvertimeBands
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a rate of the workers not on shifts taken unstated.

    Returns:
        A provisional, non-blocking issue when the band holds for workers not
        on shifts, those on shifts have another rate for the same work and the
        event leaves the status out.
    """
    band = rate.derived_band
    if (
        band is None
        or event.in_periodic_shift is not None
        or band.shift_workers is not False
    ):
        return ()
    same = {None, rate_on(band, event.event_date)}
    if all(
        not other.shift_workers
        or set(band.applies_to_kinds).isdisjoint(other.applies_to_kinds)
        or rate_on(other, event.event_date) in same
        for other in bands.bands
    ):
        return ()
    return (
        CalculationIssue(
            SHIFT_STATUS_UNKNOWN,
            f"overtime on {event.event_date.isoformat()} paid at "
            f"{rate.multiplier} ({band.code}), the rate of a worker not on "
            "shifts: the CCNL has another one for a worker on shifts; state "
            "OvertimeEvent.in_periodic_shift",
            CalculationStatus.PROVISIONAL,
            source=None if band.provenance is None else band.provenance.location,
            fact="in_periodic_shift",
            capability="overtime",
            blocks=False,
        ),
    )
