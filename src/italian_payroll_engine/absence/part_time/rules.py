"""The day of absence of a part-timer, and the notice when his days are not stated.

D.Lgs. 81/2015 art. 7 c. 2 proportions the pay "in ragione della ridotta entità
della prestazione lavorativa".  A horizontal part-timer works the days of the
full-time week, so a day is the share of the month it is at full time, taken of
the pay at his hours.  Commercio art. 88 prints it ("in tutti i casi, dividendo
l'importo mensile [...] per il divisore convenzionale 26"); most texts name only
the hourly quota or the proportion of the clauses, and there it is the reading
of the engine, declared with the amount of the other one in the files read for it.

A vertical part-timer works fewer days, each worth more: his day is refused
when the pattern is stated (:mod:`~italian_payroll_engine.absence.unit.rules`).  A
pattern
with hours on every day of the full-time week is that of a horizontal part time
(:func:`~italian_payroll_engine.employment.full_time.rules.is_vertical`), also when they
are
uneven: a long day and a short one deduct the same quota, as for a full-timer.
When none is stated, the day is taken as horizontal and :func:`absence_notices`
says so.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.policies import verified_rules
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["DAY_TAKEN_AS_HORIZONTAL", "absence_notices"]

#: Notice of a day of absence of a part-timer who states no pattern.
DAY_TAKEN_AS_HORIZONTAL = "part_time_day_taken_as_horizontal"


def _by_the_day(event: AbsenceEvent, terms: HourlyTerms) -> bool:
    """Return whether ``event`` deducts daily quotas.

    Returns:
        False for an absence of hours, for a CCNL that deducts each hour or has
        no verified rule, and in a month without any pay, which is not divided.
    """
    found, rules = terms.deduction, verified_rules(terms, event.event_date)
    if event.working_days is None or isinstance(rules, str):
        return False
    if found is not None and found.whole_month:
        return False
    return rules.daily_divisor_method is not DailyDivisorMethod.BY_HOURLY


def absence_notices(
    event: AbsenceEvent, terms: HourlyTerms
) -> tuple[CalculationIssue, ...]:
    """Return the notices of an absence deducted at the quota of the CCNL.

    Args:
        event: An unpaid absence without the caller's rate.
        terms: The hourly terms of the run, with the ``deduction`` of the event.

    Returns:
        The notice of the month on the days stated, and that of a part-timer
        without a pattern whose days deduct a daily quota.
    """
    found = terms.deduction
    notices = () if found is None or found.notice is None else (found.notice,)
    if not terms.part_time or terms.pattern is not None:
        return notices
    if not _by_the_day(event, terms):
        return notices
    message = (
        f"the absence from {event.event_date} deducts {event.working_days} daily "
        "quotas of the pay at the hours of the worker, as for a horizontal part "
        "time on the days of the full-time week, and no work pattern is stated: a "
        "day of a vertical or mixed part time is worth more; state the hours of "
        "each weekday in Employment.work_pattern (WorkPattern.weekday_hours), and "
        "for such a part time the rate in AbsenceEvent.hourly_rate"
    )
    issue = CalculationIssue(
        code=DAY_TAKEN_AS_HORIZONTAL,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        fact="work_pattern",
        capability="absence",
        blocks=False,
    )
    return (*notices, issue)
