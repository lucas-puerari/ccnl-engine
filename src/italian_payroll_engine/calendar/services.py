"""Standard payroll calendar of a CCNL and the effective calendar of a year."""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.extra_month.entitlement.models import (
    ExtraMonthEntitlement,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.schedule.rules import check_accrual_month

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.calendar.inputs import CalendarOverride
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule

__all__ = ["effective_calendar", "standard_calendar"]


def standard_calendar(
    ccnl: CCNL, year: int, as_of: date, employment: EmploymentPeriod | None = None
) -> WorkCalendar:
    """Return the calendar the CCNL grants for ``year``.

    Args:
        ccnl: The contract, whose ``additional_months`` sets the extra months.
        year: Tax year of the calendar.
        as_of: Date at which ``additional_months`` is read.
        employment: Hire date used to defer an advance for late hires.

    Returns:
        :meth:`WorkCalendar.from_additional_months` of the CCNL entitlement,
        with the default payment months but the quattordicesima in the last
        month its clause accrues it over (``parameters.fourteenth_accrual``;
        Operai agricoli art. 53: 30 April).
    """
    with rule_scope(ruleset=ccnl.meta.ccnl_id, feature="additional_months"):
        months = ccnl.parameters.additional_months.value_at(as_of)
    entitlement = ExtraMonthEntitlement.of(months)
    clause = ccnl.parameters.fourteenth_accrual
    if clause is None:
        return WorkCalendar.from_additional_months(year, entitlement)
    advance = clause.advance_payment_month
    month = clause.last_month
    if advance is not None:
        cutoff = clause.late_hire_cutoff or (
            advance,
            calendar.monthrange(year, advance)[1],
        )
        if employment is None or employment.started_on <= date(year, *cutoff):
            month = advance
    standard = WorkCalendar.from_additional_months(
        year, entitlement, fourteenth_payment_month=month
    )
    return replace(
        standard,
        extra_months=tuple(
            replace(extra, accrual_window_start_month=clause.first_month)
            if extra.kind is ExtraMonthKind.FOURTEENTH
            else extra
            for extra in standard.extra_months
        ),
    )


def advance_schedules(
    ccnl: CCNL, year: int, as_of: date, employment: EmploymentPeriod | None
) -> tuple[ExtraMonthSchedule, ...]:
    """Find advances whose window differs from the withholding projection default.

    Returns:
        Only the schedules of extra months actually payable in advance.
    """
    clause = ccnl.parameters.fourteenth_accrual
    if clause is None or clause.advance_payment_month is None:
        return ()
    return tuple(
        s
        for s in standard_calendar(ccnl, year, as_of, employment).extra_months
        if s.advances
    )


def effective_calendar(
    ccnl: CCNL,
    year: int,
    override: CalendarOverride | None,
    employment: EmploymentPeriod | None = None,
) -> WorkCalendar:
    """Return the calendar a payroll year runs on.

    Args:
        ccnl: The contract of the year.
        year: Tax year.
        override: Validated replacement of the standard calendar, or ``None``.
        employment: Hire date used to defer an advance for late hires.

    Returns:
        The standard calendar read on 1 January, or on the first day of
        ``additional_months`` when the bundle starts it later in the year,
        or the override once
        :meth:`~italian_payroll_engine.calendar.inputs.CalendarOverride.resolve`
        accepts it against that standard calendar.  A CCNL whose data start
        within the year so computes the runs from that day, and a run before
        it reports the rule it misses (its base salary), not the calendar.
        An override that moves the quattordicesima out of the last month its
        clause accrues it over is refused
        (:func:`~italian_payroll_engine.extra_month.schedule.rules.check_accrual_month`).
    """
    first = ccnl.parameters.additional_months.periods[0].valid_from
    as_of = first if first.year == year else date(year, 1, 1)
    standard = standard_calendar(ccnl, year, as_of, employment)
    if override is None:
        return standard
    resolved = override.resolve(standard)
    for extra in resolved.extra_months:
        check_accrual_month(
            ccnl, extra.kind, year, extra.payment_month, field="calendar_override"
        )
    return resolved
