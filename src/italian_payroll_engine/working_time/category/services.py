"""Work whose premium goes by a category the run does not know.

A CCNL can print a column of premiums for the operai and one for the
impiegati, at a level that holds both (Terme art. 24: Sunday overtime at 50%
or 65%).  Without ``Employment.category`` the event is priced in each of the
categories: the premium they share is paid; when they differ, or only one of
them has a premium, none is chosen.  The hours are then paid without it and
the run names the missing fact, for that work only
(:data:`PREMIUM_CATEGORY_UNKNOWN`).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.employment.fact.category.rules import CATEGORY_FACT
from italian_payroll_engine.errors import PayrollEngineError
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.event.standard.handlers import _standard_event_gross
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.results import WorkResolution
from italian_payroll_engine.working_time.services import resolve_work_event
from italian_payroll_engine.working_time.tfr.policies import in_tfr_terms
from italian_payroll_engine.working_time.tfr.rules import tfr_share

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands
    from italian_payroll_engine.working_time.results import TimeWorkEvent

__all__ = ["PREMIUM_CATEGORY_UNKNOWN", "premium_terms", "resolve_worked_event"]

#: Issue of a premium the CCNL sets by a category the run does not know.
PREMIUM_CATEGORY_UNKNOWN = "premium_category_unknown"
_ZERO, _ONE = Decimal("0.00"), Decimal(1)

type _Terms = tuple[CCNLOvertimeBands, HourlyTerms]


def _asks_premium(event: TimeWorkEvent) -> bool:
    """Return whether the CCNL sets the premium of ``event``.

    Returns:
        ``False`` for an absence and for a premium the caller states.
    """
    if isinstance(event, AbsenceEvent):
        return False
    if isinstance(event, OvertimeEvent):
        return event.multiplier is None
    return event.supplement_amount is None


def _by_category(bands: CCNLOvertimeBands, hourly: HourlyTerms) -> list[_Terms]:
    return [
        (
            replace(
                bands,
                bands=premiums.overtime,
                unstated_role_kinds=premiums.unstated_role_kinds,
            ),
            replace(hourly, ccnl=premiums.ccnl, by_category=()),
        )
        for premiums in hourly.by_category
    ]


def _priced(event: TimeWorkEvent, terms: _Terms) -> WorkResolution | None:
    """Return ``event`` priced on ``terms``.

    Returns:
        The resolution; ``None`` when these terms do not price the event.
    """
    try:
        return resolve_work_event(event, *terms)
    except PayrollEngineError:
        return None


def premium_terms(
    event: TimeWorkEvent, bands: CCNLOvertimeBands, hourly: HourlyTerms
) -> _Terms | None:
    """Return the overtime bands and hourly terms that price ``event``.

    Returns:
        ``bands`` and ``hourly`` when the category is known, no premium goes
        by it or the caller states the premium; the terms of a category when
        every category pays the event alike, or none prices it; ``None``
        when the premium depends on the category.
    """
    if not hourly.by_category or not _asks_premium(event):
        return bands, hourly
    terms = _by_category(bands, hourly)
    paid = [
        None if priced is None else (priced.event, priced.apart)
        for priced in (_priced(event, each) for each in terms)
    ]
    return terms[0] if all(each == paid[0] for each in paid) else None


def resolve_worked_event(
    event: TimeWorkEvent, bands: CCNLOvertimeBands, hourly: HourlyTerms
) -> WorkResolution:
    """Return ``event`` as paid, with what of its pay the TFR base holds.

    An individual element out of the TFR, as the one of an omitted fund
    ("escluso il TFR"), is in the hour and in its premium and not in the TFR
    base: the share is that of the event paid without it.

    Returns:
        The resolution of :func:`_resolved`.
    """
    paid = _resolved(event, bands, hourly)
    without = in_tfr_terms(hourly)
    if without is hourly or isinstance(event, AbsenceEvent):
        return paid
    return replace(paid, tfr=_resolved(event, bands, without).tfr)


def _resolved(
    event: TimeWorkEvent, bands: CCNLOvertimeBands, hourly: HourlyTerms
) -> WorkResolution:
    """Return ``event`` as paid, its premium left out when it asks the category.

    Args:
        event: A work-time or absence event of the run.
        bands: Overtime bands of the CCNL for the worker's level.
        hourly: Hourly terms of the run, with the premiums by category.

    Returns:
        The resolution of
        :func:`~italian_payroll_engine.working_time.services.resolve_work_event`; for a
        premium that depends on the unknown category, that of the hours
        without the premium, with an incomplete issue.
    """
    terms = premium_terms(event, bands, hourly)
    if terms is not None or isinstance(event, AbsenceEvent):
        return resolve_work_event(event, *(terms or (bands, hourly)))
    priced = [
        found
        for found in (_priced(event, each) for each in _by_category(bands, hourly))
        if found is not None
    ]
    if isinstance(event, OvertimeEvent):
        paid = resolve_work_event(
            replace(event, multiplier=_hour_multiplier(event, priced)),
            replace(bands, bands=()),
            hourly,
        )
    else:
        apart = min(found.apart for found in priced)
        paid = WorkResolution(
            replace(event, supplement_amount=_ZERO),
            apart=apart,
            tfr=tfr_share(hourly.ccnl, event, apart, None),
        )
    issue = _issue(event)
    decision = CalculationDecision(
        capability=present(issue.capability),
        status=CalculationStatus.INCOMPLETE,
        reason_code=PREMIUM_CATEGORY_UNKNOWN,
        rule=hourly.rule_of("work_rules.time_supplements"),
        rule_version=hourly.version,
        inputs={CATEGORY_FACT: "not_stated"},
        amount=_standard_event_gross(paid.event) + paid.apart,
    )
    return replace(
        paid,
        decisions=(*paid.decisions, decision),
        issues=(*paid.issues, *_shared_issues(priced), issue),
        limitations=tuple(
            text
            for text in priced[0].limitations
            if all(text in found.limitations for found in priced)
        ),
    )


def _shared_issues(priced: list[WorkResolution]) -> tuple[CalculationIssue, ...]:
    """Return the issues the event has whatever the category.

    Returns:
        Those of the first resolution whose code every other one has: the
        hours of the event the engine does not post, for one.
    """
    codes = [{issue.code for issue in found.issues} for found in priced]
    return tuple(
        issue for issue in priced[0].issues if all(issue.code in each for each in codes)
    )


def _hour_multiplier(event: OvertimeEvent, priced: list[WorkResolution]) -> Decimal:
    """Return the multiplier of the hour alone.

    Returns:
        One; zero for hours the bands pay the premium of only, already in the
        monthly pay (hours moved under an elastic clause).
    """
    multipliers = [
        getattr(found.event, "multiplier", None) or _ZERO for found in priced
    ]
    return _ONE if event.banked or min(multipliers) >= _ONE else _ZERO


def _issue(event: TimeWorkEvent) -> CalculationIssue:
    left = "no supplement is added"
    if isinstance(event, OvertimeEvent):
        left = "the hours are paid without it"
        work, capability = f"{event.kind.value} overtime", "overtime"
    elif isinstance(event, NightShiftEvent):
        work, capability = "night work", "night_work"
    elif isinstance(event, HolidayWorkEvent):
        work, capability = "holiday work", "holiday_work"
    else:
        work, capability = "shift work", "shift_work"
    return CalculationIssue(
        code=PREMIUM_CATEGORY_UNKNOWN,
        message=(
            f"the CCNL sets the premium of the {work} of "
            f"{event.event_date.isoformat()} by the category of the worker, which "
            f"neither the level nor the request gives: {left}; state "
            "Employment.category"
        ),
        status=CalculationStatus.INCOMPLETE,
        capability=capability,
        fact=CATEGORY_FACT,
    )
