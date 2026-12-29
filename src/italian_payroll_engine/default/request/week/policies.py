"""Default policies for the days of the week the worker works."""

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

__all__ = ["WEEK_DEFAULTS"]

WEEK_DEFAULTS: Mapping[str, FieldDefault] = {
    "Employment.full_time_week_days": requires_fact(
        "inps_employee",
        "employment.full_time_week_days",
        FactEnforcement.REPORTED,
        "the daily divisor of the CCNL absence rule, whatever the week; an "
        "unpaid absence with a Saturday of a worker paid below the INPS minimum "
        "has a missing_fact full_time_week_days blocker when five days and six "
        "give different contributions",
    ),
    "Employment.rota": absence_is_fact(
        "the leave days of the CCNL default rota (FEDERDAT: 5+1, 25 days)"
    ),
    "Employment.work_pattern": requires_fact(
        "sunday_holiday",
        "employment.work_pattern",
        FactEnforcement.REPORTED,
        "a horizontal part time or a full time: every month is worked and "
        "weekly_hours alone sets the part-time ratio; a holiday of an hourly "
        "domestic worker counts as worked and a day of absence of a part-timer as "
        "one of the full-time week, all alike, with a non-blocking notice on it",
    ),
    "Employment.weekly_rest_day": absence_is_fact(
        "the rest on Sunday, the day of L. 370/1934 art. 3"
    ),
}
