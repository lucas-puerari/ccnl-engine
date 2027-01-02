"""Values of a work-time event the caller leaves to the CCNL.

One resolution serves the event handler, which posts the event, and the
caller-supplied decisions, which report the amount the caller's values
produced: both read the same paid event.

- An overtime event takes its multiplier from the CCNL band
  (:mod:`~italian_payroll_engine.working_time.overtime.policies`) and, without
  ``hourly_rate``, the hourly base of the CCNL
  (:mod:`~italian_payroll_engine.working_time.hourly.policies`); a band paid in EUR
  per hour needs no hourly rate.
- A night, holiday or shift event without ``supplement_amount`` takes the
  CCNL band of its work
  (:mod:`~italian_payroll_engine.working_time.supplement.policies`).
- An absence without ``hourly_rate`` takes the quota of the CCNL absence
  rule (:mod:`~italian_payroll_engine.absence.policies`).

Each derived value records an engine decision; a value the caller states is
applied as given and reported by
:func:`~italian_payroll_engine.period.decision.override.services.caller_supplied_decisions`.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.month.services import priced_absence
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    HolidayWorkEvent,
    OvertimeEvent,
)
from italian_payroll_engine.event.standard.handlers import _standard_event_gross
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.overtime.assignment.rules import (
    assignment_absorption,
)
from italian_payroll_engine.working_time.overtime.exclusion.rules import (
    role_exclusion_notices,
)
from italian_payroll_engine.working_time.overtime.hourly.rules import (
    HOURLY_RATE_DERIVED,
    hourly_paid,
)
from italian_payroll_engine.working_time.overtime.limit.rules import limit_notices
from italian_payroll_engine.working_time.overtime.multiweek.rules import (
    with_multiweek_premium,
)
from italian_payroll_engine.working_time.overtime.policies import (
    band_decision,
    overtime_issues,
    resolve_overtime_rate,
)
from italian_payroll_engine.working_time.overtime.quota.rules import (
    EXEMPT_QUOTA_UNKNOWN,
    quota_premium,
)
from italian_payroll_engine.working_time.overtime.rest_day.rules import rest_day_notices
from italian_payroll_engine.working_time.overtime.supplementary.rules import (
    SUPPLEMENTARY_UNKNOWN,
    excess_rate,
    missing_fact,
)
from italian_payroll_engine.working_time.overtime.tier.policies import exception_notices
from italian_payroll_engine.working_time.overtime.validators import check_banked
from italian_payroll_engine.working_time.results import TimeWorkEvent, WorkResolution
from italian_payroll_engine.working_time.supplement.added.rules import added_supplement
from italian_payroll_engine.working_time.supplement.policies import (
    resolve_supplement,
    supplement_decision,
    supplement_issue,
)
from italian_payroll_engine.working_time.supplement.rest.rules import holiday_rest_pay
from italian_payroll_engine.working_time.supplement.sunday.rules import (
    sunday_night_issue,
)
from italian_payroll_engine.working_time.tfr.policies import stated_band
from italian_payroll_engine.working_time.tfr.rules import (
    TfrShare,
    ordinary_pay,
    tfr_share,
)
from italian_payroll_engine.working_time.week.shift.rules import (
    shift_week_notices,
    shift_week_terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands

__all__ = ["HOURLY_RATE_DERIVED", "resolve_work_event"]


def _overtime(
    event: OvertimeEvent, bands: CCNLOvertimeBands, hourly: HourlyTerms
) -> WorkResolution:
    """Return an overtime event with its multiplier and hourly rate.

    Returns:
        The paid event, the band and hourly rate decisions and the issues.
    """
    _check_overtime_bank_tier(event, bands)
    rate = resolve_overtime_rate(event, bands)
    check_banked(event, bands.bank_share, rate.hourly_amount)
    overtime_hourly, absorbed = assignment_absorption(event, hourly)
    paid, decisions = hourly_paid(event, rate, overtime_hourly)
    if absorbed is not None:
        return WorkResolution(replace(paid, multiplier=Decimal(0)), (absorbed,))
    if event.banked:
        share = present(bands.bank_share)
        paid_by = rate.derived_band
        hour = Decimal(paid_by is None or paid_by.hour_paid)
        premium = bands.bank_fixed_premium
        multiplier = (
            (present(paid.multiplier) - hour) * share if premium is None else premium
        )
        paid = replace(paid, multiplier=multiplier)
        if decisions:
            decisions[0] = replace(decisions[0], amount=_standard_event_gross(paid))
        decisions.append(
            CalculationDecision(
                capability="overtime",
                status=CalculationStatus.FINAL,
                reason_code="overtime_bank_premium",
                rule=f"{bands.ruleset}:work_rules.time_supplements.overtime_bank_share",
                rule_version=bands.version,
                inputs={"hours": event.hours, "premium_share": share},
                source=None
                if bands.bank_source is None
                else bands.bank_source.location,
                amount=_standard_event_gross(paid),
            )
        )
    missing: tuple[CalculationIssue, ...] = ()
    if not event.banked:
        band = band_decision(paid, rate, bands, _standard_event_gross(paid))
        decisions.extend(() if band is None else (band,))
        paid, missing = _with_yearly_rules(event, paid, bands, decisions)
    issues = overtime_issues(event, rate) + missing
    notices = exception_notices(event, rate, bands)
    notices += role_exclusion_notices(event, rate, bands)
    notices += limit_notices(
        event,
        bands.annual_limits,
        patterned=bands.patterned,
        vertical_workdays=bands.vertical_workdays,
    )
    notices += rest_day_notices(event, rate, bands)
    own = None if rate.band is None else rate.band.tfr
    return WorkResolution(
        paid,
        tuple(decisions),
        issues + notices,
        tfr=tfr_share(
            hourly.ccnl, event, _standard_event_gross(paid), own, ordinary_pay(paid)
        ),
    )


def _check_overtime_bank_tier(event: OvertimeEvent, bands: CCNLOvertimeBands) -> None:
    """Reject an election inconsistent with a declared yearly bank position.

    Raises:
        InvalidInputError: When the caller's banking choice or hours cross a tier.
    """
    before = event.annual_overtime_hours_before
    if before is None or bands.flex_hours is None or bands.cash_after_hours is None:
        return
    after = before + event.hours
    if before < bands.flex_hours < after or before < bands.cash_after_hours < after:
        msg = "Overtime crosses a bank tier; split the event at the boundary"
        raise InvalidInputError(msg, field="OvertimeEvent.hours", feature="overtime")
    if after > bands.cash_after_hours + bands.flex_hours:
        msg = "Yearly overtime exceeds the bank and paid-hour ceiling"
        raise InvalidInputError(msg, field="OvertimeEvent.hours", feature="overtime")
    if event.kind.value == "weekday" and before < bands.flex_hours and not event.banked:
        msg = "First yearly flexibility hours require compensatory rest"
        raise InvalidInputError(msg, field="OvertimeEvent.banked", feature="overtime")
    if before >= bands.cash_after_hours and event.banked:
        msg = "Hours past the optional bank tier are payable only in cash"
        raise InvalidInputError(msg, field="OvertimeEvent.banked", feature="overtime")


def _with_yearly_rules(
    event: OvertimeEvent,
    paid: OvertimeEvent,
    bands: CCNLOvertimeBands,
    decisions: list[CalculationDecision],
) -> tuple[OvertimeEvent, tuple[CalculationIssue, ...]]:
    """Apply the supplementary share, the exempt quota and the multi-week hours.

    Returns:
        The paid event and the issues of the missing facts; the decisions
        of the rules applied are appended to ``decisions``.
    """
    issues: list[CalculationIssue] = []
    for step in (
        _with_supplementary_excess,
        _with_quota_premium,
        with_multiweek_premium,
    ):
        paid, extra, issue = step(event, paid, bands)
        decisions.extend(() if extra is None else (extra,))
        issues.extend(() if issue is None else (issue,))
    return paid, tuple(issues)


def _with_supplementary_excess(
    event: OvertimeEvent, paid: OvertimeEvent, bands: CCNLOvertimeBands
) -> tuple[OvertimeEvent, CalculationDecision | None, CalculationIssue | None]:
    """Pay the supplementary hours past the yearly share at their rate.

    The hours within the share keep the base band; a multiplier the caller
    states is applied as given.

    Returns:
        As :func:`_with_quota_premium`.
    """
    excess = excess_rate(
        event,
        bands.supplementary_excess,
        day=bands.day,
        agreed_weekly=bands.agreed_weekly,
    )
    if excess is None or event.multiplier is not None or paid.multiplier is None:
        return paid, None, None
    rule = present(bands.supplementary_excess)
    if excess.unknown:
        if rule.weekly:
            if bands.agreed_weekly is None:
                return (
                    paid,
                    None,
                    missing_fact(
                        SUPPLEMENTARY_UNKNOWN, "weekly_hours", owner="Employment"
                    ),
                )
            fact = "weekly_supplementary_hours_before"
        else:
            fact = (
                "supplementary_hours_before"
                if event.supplementary_hours_before is None
                else rule.agreed_hours_fact
            )
        return paid, None, missing_fact(SUPPLEMENTARY_UNKNOWN, fact)
    base = paid.multiplier - 1
    multiplier = paid.multiplier + (excess.rate - base) * excess.hours / event.hours
    paid = replace(paid, multiplier=multiplier)
    return (
        paid,
        CalculationDecision(
            capability="overtime",
            status=CalculationStatus.FINAL,
            reason_code="part_time_supplementary_excess",
            rule=f"{bands.ruleset}:work_rules.time_supplements.supplementary_excess",
            rule_version=bands.version,
            inputs={
                "hours": event.hours,
                "threshold_hours": excess.threshold,
                "hours_past_threshold": excess.hours,
                "base_rate": base,
                "excess_rate": excess.rate,
            },
            source=rule.provenance.location,
            amount=_standard_event_gross(paid),
        ),
        None,
    )


def _with_quota_premium(
    event: OvertimeEvent, paid: OvertimeEvent, bands: CCNLOvertimeBands
) -> tuple[OvertimeEvent, CalculationDecision | None, CalculationIssue | None]:
    """Add the premium past the yearly exempt quota to ``paid``.

    A multiplier the caller states is applied as given.

    Returns:
        The event with the premium, its decision and no issue; the event
        unchanged with a missing-fact issue when a fact the premium needs
        is missing; the event unchanged alone when the CCNL sets no such
        premium for it.
    """
    premium = quota_premium(event, bands.exempt_quota, bands.headcount)
    if premium is None or event.multiplier is not None or paid.multiplier is None:
        return paid, None, None
    if premium.unknown:
        return paid, None, missing_fact(EXEMPT_QUOTA_UNKNOWN, "in_periodic_shift")
    before, quota = event.exempt_quota_hours_before, premium.quota
    exempt = present(bands.exempt_quota)
    before, quota = present(before), present(quota)
    paid = replace(paid, multiplier=paid.multiplier + premium.multiplier)
    return (
        paid,
        CalculationDecision(
            capability="overtime",
            status=CalculationStatus.FINAL,
            reason_code="overtime_exempt_quota_premium",
            rule=f"{bands.ruleset}:work_rules.time_supplements.overtime_exempt_quota",
            rule_version=bands.version,
            inputs={
                "hours_before": before,
                "hours": event.hours,
                "quota_hours": Decimal(quota),
                "hours_past_quota": premium.hours,
                "rate": premium.rate,
            },
            source=exempt.provenance.location,
            amount=_standard_event_gross(paid),
        ),
        None,
    )


def resolve_work_event(
    event: TimeWorkEvent, bands: CCNLOvertimeBands, hourly: HourlyTerms
) -> WorkResolution:
    """Return :func:`_priced` at the hour of the week the event states.

    Returns:
        The resolution, with :func:`shift_week_notices`.
    """
    if isinstance(event, HolidayWorkEvent) and event.unrested_hours is not None:
        return holiday_rest_pay(event, event.unrested_hours, hourly)
    paid = _priced(event, bands, shift_week_terms(event, hourly))
    return replace(paid, issues=paid.issues + shift_week_notices(event, hourly))


def _priced(
    event: TimeWorkEvent, bands: CCNLOvertimeBands, hourly: HourlyTerms
) -> WorkResolution:
    """Return ``event`` with every value it is paid with.

    Args:
        event: A work-time or absence event of the run.
        bands: Overtime bands of the CCNL for the worker's level.
        hourly: Hourly terms of the run.

    Returns:
        The paid event with the decisions and issues of the derived values;
        an event whose values are all the caller's comes back unchanged.
        A value left to a CCNL that does not set it for the event rejects
        the event with :class:`~italian_payroll_engine.errors.InvalidInputError`.
    """
    if isinstance(event, OvertimeEvent):
        return _overtime(event, bands, hourly)
    if isinstance(event, AbsenceEvent):
        return WorkResolution(*priced_absence(event, hourly))
    if event.supplement_amount is not None:
        band = stated_band(event, hourly)
        amount = event.supplement_amount
        share = tfr_share(hourly.ccnl, event, amount, band.tfr if band else None)
        ordinary = band is not None and band.ordinary_tax
        return WorkResolution(event, tfr=share, ordinary_tax=ordinary)
    pay = resolve_supplement(event, hourly)
    found = supplement_issue(event, pay), sunday_night_issue(event, pay.band)
    pays = (pay, *filter(None, (added_supplement(event, hourly),)))
    return WorkResolution(
        replace(event, supplement_amount=sum((p.amount for p in pays), Decimal(0))),
        tuple(supplement_decision(event, p, hourly) for p in pays),
        tuple(filter(None, found)),
        apart=pay.apart,
        ordinary_tax=pay.band.ordinary_tax,
        tfr=sum(
            (
                tfr_share(hourly.ccnl, event, p.amount + p.apart, p.band.tfr)
                for p in pays
            ),
            TfrShare(),
        ),
    )
