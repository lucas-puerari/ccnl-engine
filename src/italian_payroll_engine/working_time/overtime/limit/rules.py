"""Notices of the overtime and elastic hours past a yearly limit of the CCNL."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.working_time.types import OvertimeKind

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.event.facade import OvertimeEvent
    from italian_payroll_engine.working_time.overtime.limit.models import AnnualLimits

__all__ = [
    "CONSENT_NEEDED",
    "ELASTIC_LIMIT_PASSED",
    "OVERTIME_LIMIT_PASSED",
    "SUPPLEMENTARY_LIMIT_PASSED",
    "limit_notices",
]


#: Notice of overtime past the yearly limit of the CCNL.
OVERTIME_LIMIT_PASSED = "overtime_annual_limit_passed"
#: Notice of overtime past the hours the employer may require without consent.
CONSENT_NEEDED = "overtime_worker_consent_needed"
#: Notice of elastic hours past the yearly share of the part-time hours.
ELASTIC_LIMIT_PASSED = "elastic_annual_limit_passed"
#: Notice of supplementary hours past the yearly limit of the CCNL.
SUPPLEMENTARY_LIMIT_PASSED = "supplementary_annual_limit_passed"

_ELASTIC_KINDS = frozenset({
    OvertimeKind.ELASTIC_INCREASE,
    OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE,
})

#: Kinds of overtime proper: not part-time, multi-week or teaching hours.
_OVERTIME_KINDS = frozenset({
    OvertimeKind.WEEKDAY,
    OvertimeKind.NIGHT,
    OvertimeKind.HOLIDAY,
    OvertimeKind.HOLIDAY_COMPENSATORY_REST,
    OvertimeKind.REST_DAY,
    OvertimeKind.NIGHT_HOLIDAY,
    OvertimeKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
    OvertimeKind.NIGHT_SUNDAY,
    OvertimeKind.SATURDAY,
    OvertimeKind.SUNDAY,
})


def limit_notices(
    event: OvertimeEvent,
    limits: AnnualLimits | None,
    *,
    patterned: bool = False,
    vertical_workdays: frozenset[int] | None = None,
) -> tuple[CalculationIssue, ...]:
    """Return the notices of a yearly limit ``event`` passes.

    Args:
        event: The overtime event.
        limits: The yearly limits of the CCNL, if it has any.
        patterned: Whether the worker has a vertical or mixed part time.
        vertical_workdays: Scheduled weekdays of a stated vertical part time.

    Returns:
        A notice of the elastic or supplementary hours past the yearly hours
        or share, or of the overtime past the limit or past the hours free of
        consent; none when the CCNL sets no limit for the event or a fact it
        needs is missing.
    """
    if limits is None:
        return ()
    if event.kind in _ELASTIC_KINDS:
        limited = patterned or not limits.elastic_patterned_only
        share = limits.elastic_share if limited else None
        return _yearly(event, limits, limits.elastic_hours, share)
    if event.kind in {OvertimeKind.SUPPLEMENTARY, OvertimeKind.SUPPLEMENTARY_NIGHT}:
        hours, share = limits.supplementary_hours, limits.supplementary_share
        return _yearly(event, limits, hours, share)
    if vertical_workdays is not None and limits.vertical_overtime is not None:
        return _vertical_notices(event, limits, vertical_workdays)
    return _overtime(event, limits)


def _vertical_notices(
    event: OvertimeEvent, limits: AnnualLimits, days: frozenset[int]
) -> tuple[CalculationIssue, ...]:
    """Check the narrower calendar cap and scheduled days, without cutting pay.

    Returns:
        Any exceeded-hours or out-of-pattern notice on overtime proper.
    """
    rule = limits.vertical_overtime
    if rule is None or event.kind not in _OVERTIME_KINDS:
        return ()
    vertical = limits.model_copy(
        update={
            "overtime_hours": rule.hours,
            "consent_hours": None,
            "provenance": rule.provenance,
        }
    )
    notices = _overtime(event, vertical)
    if event.event_date.weekday() in days:
        return notices
    return (
        *notices,
        *_notice(
            "vertical_overtime_outside_schedule",
            "vertical part-time overtime outside a scheduled workday; paid as worked",
            vertical,
        ),
    )


def _overtime(
    event: OvertimeEvent, limits: AnnualLimits
) -> tuple[CalculationIssue, ...]:
    """Return the notice of overtime past the limit or the hours free of consent.

    Returns:
        None for another kind of hours or without those of the year before.
    """
    before = event.annual_overtime_hours_before
    if event.kind not in _OVERTIME_KINDS or before is None:
        return ()
    total = before + event.hours
    limit = limits.overtime_hours
    if limit is not None and total > limit:
        message = (
            f"overtime on {event.event_date.isoformat()}: {total} hours in the "
            f"year, past the CCNL limit of {limit}; paid as worked"
        )
        return _notice(OVERTIME_LIMIT_PASSED, message, limits)
    consent = limits.consent_hours
    if limit is None or consent is None or total <= limit - consent:
        return ()
    message = (
        f"overtime on {event.event_date.isoformat()}: {total} hours in the "
        f"year; past {limit - consent} the CCNL requires the worker's consent"
    )
    return _notice(CONSENT_NEEDED, message, limits)


def _yearly(
    event: OvertimeEvent,
    limits: AnnualLimits,
    cap: Decimal | None,
    share: Decimal | None,
) -> tuple[CalculationIssue, ...]:
    """Return the notice of part-time hours past ``cap`` or ``share`` in the year.

    Returns:
        None without a limit, the hours of the year before the event or, for
        a share, the agreed annual hours.
    """
    before, agreed = event.yearly_overtime_hours_before, event.agreed_annual_hours
    limit = f"the CCNL limit of {cap}"
    if cap is None and share is not None and agreed is not None:
        cap = share * agreed
        limit = f"{cap} ({share} of the agreed annual hours)"
    if cap is None or before is None or before + event.hours <= cap:
        return ()
    elastic = event.kind in _ELASTIC_KINDS
    message = (
        f"{'elastic' if elastic else 'supplementary'} hours on "
        f"{event.event_date.isoformat()}: {before + event.hours} in the year, "
        f"past {limit}; paid as worked"
    )
    code = ELASTIC_LIMIT_PASSED if elastic else SUPPLEMENTARY_LIMIT_PASSED
    return _notice(code, message, limits)


def _notice(
    code: str, message: str, limits: AnnualLimits
) -> tuple[CalculationIssue, ...]:
    return (
        CalculationIssue(
            code,
            message,
            CalculationStatus.FINAL,
            source=limits.provenance.location,
            capability="overtime",
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )
