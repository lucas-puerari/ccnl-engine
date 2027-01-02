"""Defaults of the yearly facts of an overtime event."""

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

__all__ = ["FROM_CCNL", "OCCASIONAL", "OVERTIME_DEFAULTS", "third_shift_week"]

OCCASIONAL = (
    "occasional work, out of the TFR where the CCNL is silent, with the notice "
    "supplement_regularity_unstated"
)
FROM_CCNL = (
    "the value the CCNL sets, derived from its sourced rule; where the CCNL "
    "sets none the engine applies, the event is rejected"
)


def third_shift_week(feature: str) -> FieldDefault:
    """Return the default of ``third_shift_week`` on the events of ``feature``.

    Returns:
        A reported fact, for the CCNL that has another hour in that week.
    """
    return requires_fact(
        feature,
        "event.third_shift_week",
        FactEnforcement.REPORTED,
        "the hour of the other weeks, with the notice third_shift_week_unknown "
        "where the CCNL has another one in the week of the third shift (Area "
        "comunicazione arts. 25 and 60: the month over 156)",
    )


#: Classification of the yearly facts of an overtime event.
OVERTIME_DEFAULTS: Mapping[str, FieldDefault] = {
    "CallBackEvent.at_night": absence_is_fact("a call answered by day"),
    "SeparateWorkEvent.time": absence_is_fact("work done by day"),
    "OvertimeEvent.hourly_rate": absence_is_fact(FROM_CCNL),
    "OvertimeEvent.non_occasional": absence_is_fact(OCCASIONAL),
    "OvertimeEvent.banked": absence_is_fact(
        "no election to bank overtime: pay the ordinary overtime hour and "
        "its full premium; a rest election must be stated by the caller"
    ),
    "OvertimeEvent.weekly_hours_before": requires_fact(
        "overtime",
        "event.weekly_hours_before",
        FactEnforcement.REPORTED,
        "unknown preceding hours of the week: threshold-only overtime bands "
        "cannot be selected without this timesheet fact or a caller multiplier; "
        "the event is rejected when no unthresholded band applies, and "
        "supplementary hours of a weekly limit take the base band with a "
        "missing_fact weekly_hours_before",
    ),
    "OvertimeEvent.exempt_quota_hours_before": absence_is_fact(
        "agreed overtime, outside the regime of the quote esenti: no premium "
        "past the yearly exempt quota"
    ),
    "OvertimeEvent.multiweek_hours_before": requires_fact(
        "overtime",
        "event.multiweek_hours_before",
        FactEnforcement.REPORTED,
        "unknown earlier hours of the multi-week schedule: a CCNL whose "
        "multi-week premiums rise past a threshold of hours pays the base band "
        "with a missing_fact multiweek_hours_before",
    ),
    "OvertimeEvent.yearly_overtime_hours_before": absence_is_fact(
        "unknown overtime hours earlier in the year: a CCNL whose overtime "
        "rate rises past yearly thresholds pays the first tier, with the "
        "provisional issue overtime_tier_not_applied"
    ),
    "OvertimeEvent.daily_hours_before": absence_is_fact(
        "the hours worked on the date before the event, known for overtime of "
        "the weekly rest day only (its holiday work and earlier overtime): "
        "otherwise a CCNL whose overtime rate rises past hours worked in the "
        "day pays the first tier, with the provisional issue "
        "overtime_tier_not_applied"
    ),
    "OvertimeEvent.annual_overtime_hours_before": absence_is_fact(
        "unknown overtime hours earlier in the year: the yearly overtime limit "
        "of the CCNL (ANCE art. 19) is not checked; it changes no amount"
    ),
    "OvertimeEvent.in_periodic_shift": requires_fact(
        "overtime",
        "event.in_periodic_shift",
        FactEnforcement.REPORTED,
        "unknown turnista status: the overtime takes the bands of the non "
        "turnisti; an event in the regime of the quote esenti in a firm up to "
        "the CCNL headcount has a missing_fact in_periodic_shift, and overtime "
        "the CCNL pays at another rate to the turnisti (Telecomunicazioni art. "
        "30, at night) the issue overtime_shift_status_unknown",
    ),
    "OvertimeEvent.third_shift_week": third_shift_week("overtime"),
    "OvertimeEvent.supplementary_hours_before": requires_fact(
        "overtime",
        "event.supplementary_hours_before",
        FactEnforcement.REPORTED,
        "unknown earlier supplementary hours in the relevant period: a CCNL "
        "with a monthly or annual share pays the base band "
        "with a missing_fact supplementary_hours_before",
    ),
    "OvertimeEvent.weekly_supplementary_hours_before": requires_fact(
        "overtime",
        "event.weekly_supplementary_hours_before",
        FactEnforcement.REPORTED,
        "no extra hours of the week in an earlier run: where a CCNL "
        "pays the premium from a later hour of the week, a week that starts in "
        "the month before has the notice overtime_supplementary_week_unknown",
    ),
    "OvertimeEvent.agreed_annual_hours": requires_fact(
        "overtime",
        "event.agreed_annual_hours",
        FactEnforcement.REPORTED,
        "unknown annual part-time hours: the share past which the "
        "supplementary rate rises is not known, the base band is paid with a "
        "missing_fact agreed_annual_hours",
    ),
    "OvertimeEvent.agreed_monthly_hours": requires_fact(
        "overtime",
        "event.agreed_monthly_hours",
        FactEnforcement.REPORTED,
        "unknown agreed monthly hours: a monthly share pays the base band "
        "with a missing_fact agreed_monthly_hours",
    ),
}
