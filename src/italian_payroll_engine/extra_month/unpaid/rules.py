"""The days without pay that accrue no extra month.

Turismo Federalberghi art. 160 c. 3: "Dall'ammontare della tredicesima
mensilità saranno detratti i ratei relativi ai periodi di assenza dal lavoro
non retribuiti per una delle cause previste dal presente Contratto", and art.
161 c. 5 sends the quattordicesima there.  Under such a clause
(``ExtraMonthAccrualRule.unpaid_periods_deducted``) the words decide, not the
``suspends_accrual`` of the caller: a day absent whole is not served, an
absence of some hours leaves the day served.  Sickness, injury, maternity and
parental leave are events of their own and follow their clauses.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.compensation.entry.absences.rules import daily_hours
from italian_payroll_engine.leave.accrual.absence.rules import (
    unpaid_absences,
    working_days,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["deducts_unpaid_periods", "unpaid_days", "unplaced_days"]

_WEEK_DAYS = 5


def deducts_unpaid_periods(ccnl: CCNL | None) -> bool:
    """Return whether ``ccnl`` takes the periods without pay off the ratei.

    Returns:
        The flag of its accrual clause, ``False`` without one.
    """
    rule = None if ccnl is None else ccnl.parameters.accrual_rule
    return rule is not None and rule.unpaid_periods_deducted


def unpaid_days(
    events: Iterable[WorkEvent],
    ccnl: CCNL | None,
    worker: PeriodCalculationRequest | Employment,
) -> frozenset[date]:
    """Return the days of ``events`` absent whole without pay.

    An absence of a reason the CCNL pays in part keeps a right to the pay.

    Args:
        events: Events of a run or of a year.
        ccnl: The contract, whose clause takes the days off.
        worker: Who states the hours and the days of the week.

    Returns:
        The days, the rest days and the holidays inside an absence of whole
        days among them; none without the clause.
    """
    if ccnl is None or not deducts_unpaid_periods(ccnl):
        return frozenset()
    absences = _unpaid(events, ccnl)
    level, holidays = ccnl.level_by_code(worker.level_code), load_national_holidays()
    week = worker.full_time_week_days or _WEEK_DAYS
    found: frozenset[date] = frozenset()
    for month in {day.replace(day=1) for e in absences for day in e.days}:
        found |= unpaid_absences(
            working_days(month, week, holidays.in_year(month.year)),
            absences,
            frozenset(),
            daily_hours(worker, ccnl, level, month),
        ).whole
    return found


def unplaced_days(
    events: Iterable[WorkEvent],
    ccnl: CCNL,
    worker: PeriodCalculationRequest | Employment,
) -> frozenset[date]:
    """Return the days of the absences that take whole days, not said which.

    Seventeen days of hours on the twenty of February leave the days absent
    whole unknown, while two hours on each of three days take none.

    Args:
        events: Events of a run or of a year.
        ccnl: The contract, whose clause takes the days without pay off.
        worker: Who states the hours and the days of the week.

    Returns:
        The days of each absence of unstated suspension worth a day or more
        that does not fill the days it covers.
    """
    level = ccnl.level_by_code(worker.level_code)
    found: set[date] = set()
    for event in _unpaid(events, ccnl):
        day = daily_hours(worker, ccnl, level, event.event_date)
        if event.suspends_accrual is None and (
            event.working_days or event.hours >= day
        ):
            found |= set(event.days)
    return frozenset(found - unpaid_days(events, ccnl, worker))


def _unpaid(events: Iterable[WorkEvent], ccnl: CCNL) -> list[AbsenceEvent]:
    rules = None if ccnl.work_rules is None else ccnl.work_rules.absence_rules
    paid = set() if rules is None else {r.reason for r in rules.reasons if r.shares}
    return [e for e in events if isinstance(e, AbsenceEvent) and e.reason not in paid]
