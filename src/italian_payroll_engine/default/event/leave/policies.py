"""Defaults of the leaves, a recall, a flexible week and two permits.

The fields of :class:`~italian_payroll_engine.events.PaternityLeaveEvent`,
:class:`~italian_payroll_engine.events.GenderViolenceLeaveEvent`,
:class:`~italian_payroll_engine.events.FlexibilityWeekEvent`,
:class:`~italian_payroll_engine.events.MilitaryRecallEvent`,
:class:`~italian_payroll_engine.events.PollingDutyEvent` and
:class:`~italian_payroll_engine.events.StudyPermitEvent`, and the two of
:class:`~italian_payroll_engine.events.AbsenceEvent` on the sickness of a child.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["LEAVE_DEFAULTS"]

#: Classification of each defaulted field of these events.
LEAVE_DEFAULTS: Mapping[str, FieldDefault] = {
    "FerieDonation.returned": absence_is_fact(
        "the need continues; reconcile the unused part once it ends"
    ),
    "LeaveTakenEvent.donation": absence_is_fact("leave taken from personal accrual"),
    "AbsenceEvent.child_born_on": requires_fact(
        "absence",
        "event.child_born_on",
        FactEnforcement.REPORTED,
        "the sickness of the child of a public employee, which the agreement "
        "pays up to a birthday; any other absence does not read it",
    ),
    "AbsenceEvent.child_paid_days_before": requires_fact(
        "absence",
        "event.child_paid_days_before",
        FactEnforcement.REPORTED,
        "the days of the year already paid for that child; any other absence "
        "does not read them",
    ),
    "PaternityLeaveEvent.paternity_base_pay": requires_fact(
        "paternity_leave",
        "event.paternity_base_pay",
        FactEnforcement.REPORTED,
        "unknown pay of the month before the leave: the indemnity is computed "
        "on the pay of the run, with a missing_fact paternity_base_pay blocker",
    ),
    "GenderViolenceLeaveEvent.violence_base_pay": requires_fact(
        "gender_violence_leave",
        "event.violence_base_pay",
        FactEnforcement.REPORTED,
        "unknown pay of the month before the leave: the indemnity is computed "
        "on the pay of the run, with a missing_fact violence_base_pay blocker",
    ),
    "FlexibilityWeekEvent.programme_hours": absence_is_fact(
        "the permit of the band the hours of the week reach, with a notice where "
        "the CCNL sets it by the programme and another one would earn more"
    ),
    "FlexibilityWeekEvent.programme_weeks": absence_is_fact(
        "the least permit of the programmes the week can be of, with a notice "
        "where the weeks a year of the programme change it"
    ),
    "FlexibilityWeekEvent.programme_high_months": absence_is_fact(
        "the stated count of whole high weeks, when available; otherwise flag "
        "an unchecked yearly duration for a week above the normal hours"
    ),
    "GenderViolenceLeaveEvent.days": absence_is_fact("no day taken whole"),
    "GenderViolenceLeaveEvent.hours": absence_is_fact("no day taken by the hour"),
    "GenderViolenceLeaveEvent.days_taken_before": absence_is_fact(
        "no day of the same leave taken before within the three years"
    ),
    "DisabilityPermitEvent.kind": absence_is_fact("a permit of L. 104/1992"),
    "DisabilityPermitEvent.permit_base_pay": requires_fact(
        "disability_permits",
        "event.permit_base_pay",
        FactEnforcement.REPORTED,
        "unknown pay of the month before a medical permit: the indemnity is "
        "computed on the pay of the run, with a missing_fact permit_base_pay "
        "blocker",
    ),
    "WeatherStopDay.on_site": requires_fact(
        "weather_stop",
        "event.days[].on_site",
        FactEnforcement.REPORTED,
        "unknown hours on the site: the rest of the pay the employer owes for a "
        "long stop is not paid, with a missing_fact on_site blocker",
    ),
    "WeatherStopEvent.days_in_year": requires_fact(
        "weather_stop",
        "event.days_in_year",
        FactEnforcement.REPORTED,
        "unknown days of CISOA of the year: they count as none, with a missing_fact "
        "days_in_year blocker when the 90 of the law could be passed",
    ),
    "WeatherStopEvent.daily_pay_before": requires_fact(
        "weather_stop",
        "event.daily_pay_before",
        FactEnforcement.REPORTED,
        "the pay of the month of the run in place of that of the month before, with "
        "a missing_fact daily_pay_before blocker in the month of a new table",
    ),
    "WeatherStopEvent.other_cause": absence_is_fact("the weather stopped the work"),
    "WeatherStopEvent.pending_hours": absence_is_fact(
        "no hour of integration of earlier months waits for INPS"
    ),
    "MilitaryRecallEvent.military_pay": requires_fact(
        "military_recall",
        "event.military_pay",
        FactEnforcement.REPORTED,
        "unknown military treatment: the days past the months at the whole pay "
        "are not paid, with a missing_fact military_pay blocker",
    ),
    "MilitaryRecallEvent.full_pay_months_used": absence_is_fact(
        "no month at the whole pay of an earlier recall in the year"
    ),
    "PollingDutyEvent.compensatory_rest": requires_fact(
        "polling_duty",
        "event.compensatory_rest",
        FactEnforcement.REPORTED,
        "unknown choice between the pay and the rest: the days are not paid, "
        "with a missing_fact compensatory_rest blocker",
    ),
    "StudyPermitEvent.days_taken_before": requires_fact(
        "leave",
        "event.days_taken_before",
        FactEnforcement.REPORTED,
        "used same-year days for a contractual exam or selection permit; "
        "the hourly kinds do not use it",
    ),
    "StudyPermitEvent.hours_taken_before": absence_is_fact(
        "no hour of the same permit taken before in the period of the allowance"
    ),
}
