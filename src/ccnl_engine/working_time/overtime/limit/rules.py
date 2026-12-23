"""Notices of the overtime and elastic hours past a yearly limit of the CCNL."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus, IssueCause
from ccnl_engine.working_time.event_kinds import OvertimeKind

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.event.facade import OvertimeEvent
    from ccnl_engine.working_time.overtime.limit.models import AnnualLimits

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
    event: OvertimeEvent, limits: AnnualLimits | None
) -> tuple[CalculationIssue, ...]:
    """Return the notices of a yearly limit ``event`` passes.

    Returns:
        A notice of the elastic hours past the yearly share or hours, of
        the supplementary hours past theirs, or of the
        overtime past the limit or past the hours free of consent; none when
        the CCNL sets no limit for the event or a fact it needs is missing.
    """
    if limits is None:
        return ()
    if event.kind in _ELASTIC_KINDS:
        return _elastic(event, limits)
    if event.kind is OvertimeKind.SUPPLEMENTARY:
        return _yearly(event, limits, limits.supplementary_hours)
    return _overtime(event, limits)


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


def _elastic(
    event: OvertimeEvent, limits: AnnualLimits
) -> tuple[CalculationIssue, ...]:
    if limits.elastic_hours is not None:
        return _yearly(event, limits, limits.elastic_hours)
    before, agreed = event.yearly_overtime_hours_before, event.agreed_annual_hours
    if limits.elastic_share is None or before is None or agreed is None:
        return ()
    cap = limits.elastic_share * agreed
    if before + event.hours <= cap:
        return ()
    message = (
        f"elastic hours on {event.event_date.isoformat()}: "
        f"{before + event.hours} in the year, past {cap} "
        f"({limits.elastic_share} of the agreed annual hours); paid as worked"
    )
    return _notice(ELASTIC_LIMIT_PASSED, message, limits)


def _yearly(
    event: OvertimeEvent, limits: AnnualLimits, cap: Decimal | None
) -> tuple[CalculationIssue, ...]:
    """Return the notice of part-time hours past ``cap`` in the year.

    Returns:
        None without a cap or the hours of the year before the event.
    """
    before = event.yearly_overtime_hours_before
    if cap is None or before is None or before + event.hours <= cap:
        return ()
    elastic = event.kind in _ELASTIC_KINDS
    message = (
        f"{'elastic' if elastic else 'supplementary'} hours on "
        f"{event.event_date.isoformat()}: {before + event.hours} in the year, "
        f"past the CCNL limit of {cap}; paid as worked"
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
