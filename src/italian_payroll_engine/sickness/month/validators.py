"""Checks of the sick days of a month against its pay and its other absences.

The sick days are deducted with the CCNL daily quota of an unpaid absence
(:mod:`._sickness_pay`); the monthly pay is a fixed amount whatever the
days of the month.  The two agree only when the payable days of the month
match the divisor.  No CCNL text the bundle holds says how a month of
sickness is deducted when they do not, so the run raises a provisional
issue instead of a silent amount:

- every payable day of the employed span is a sick day, yet the deduction
  is less than the pay the run posts: the pay of days nobody worked is left
  (24 Mondays to Saturdays of a February by 26);
- a payable day is worked, yet the deduction reaches the pay the run
  posts: the worked days are left unpaid (sick 1 to 30 of a 31-day month by
  30, day 31 counting as day 30; 26 sick days of a 27-day month by 26).

A run that pays the worker by the hour worked posts no monthly pay for the
sick days to deduct from, so it has no such mismatch.

Beside a sickness the days of another suspension, or of an unpaid absence at
the CCNL quota, are not worked.  A leave without employer pay takes the rest
of such a month (:mod:`italian_payroll_engine.absence.month.room.services`); a strike or
a leave the employer pays does not, and the pay left is the same mismatch.

An unpaid :class:`~italian_payroll_engine.event.facade.AbsenceEvent` on a sick
day counts the day twice and is rejected.  On other days of the month it is
deducted at the rate of the caller, or at a quota the sickness of the CCNL
divides otherwise (Lavoro domestico): the two do not add up to the month on
any rule, so the run raises a provisional issue.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.rules import payable_days
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterator

    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.sickness.term.rules import (
        DailyQuota,
        SicknessTerms,
    )

__all__ = [
    "QUOTA_MISMATCH",
    "WITH_UNPAID_ABSENCE",
    "check_absences_off_sick_days",
    "month_issues",
]

#: The daily quota of the sick days does not match the pay of the month.
QUOTA_MISMATCH = "sickness_month_quota_mismatch"
#: Sick days and an unpaid absence deducted with different quotas.
WITH_UNPAID_ABSENCE = "sickness_with_unpaid_absence"


def _days(first: date, last: date) -> Iterator[date]:
    for step in range((last - first).days + 1):
        yield first + timedelta(days=step)


def check_absences_off_sick_days(events: tuple[WorkEvent, ...]) -> None:
    """Reject an unpaid absence on a day of a sickness episode of the run.

    Raises:
        InvalidInputError: When an absence and an episode share a day.
    """
    episodes = [e for e in events if isinstance(e, SicknessEpisode)]
    for absence in (e for e in events if isinstance(e, AbsenceEvent)):
        last = absence.end_date or absence.event_date
        for episode in episodes:
            if episode.within(absence.event_date, last) is not None:
                msg = (
                    f"AbsenceEvent from {absence.event_date} to {last} falls on "
                    f"days of sickness episode '{episode.episode_id}': a sick "
                    "day is not an unpaid absence"
                )
                raise InvalidInputError(
                    msg, field="AbsenceEvent.event_date", feature="sickness"
                )


def _posted_units(employed: tuple[date, date], quota: DailyQuota) -> Decimal:
    """Return the units of the monthly pay the run posts.

    Returns:
        The divisor for a whole month, the payable units of a partial one
        up to the divisor.
    """
    first, last = employed
    month_end = calendar.monthrange(last.year, last.month)[1]
    if first.day == 1 and last.day == month_end:
        return quota.divisor
    units = Decimal(payable_days(quota.method, first, last, quota.rest_day))
    return min(units * (quota.daily_hours or Decimal(1)), quota.divisor)


def _quota_issue(
    employed: tuple[date, date],
    quota: DailyQuota,
    sick: frozenset[date],
    deducted: Decimal,
    absent: frozenset[date],
    pay_left: bool,
) -> CalculationIssue | None:
    """Return the issue of a deduction that does not match the days worked.

    Returns:
        The issue, ``None`` when the deduction matches.
    """
    worked = any(
        day not in sick | absent
        and payable_days(quota.method, day, day, quota.rest_day)
        for day in _days(*employed)
    )
    posted = _posted_units(employed, quota)
    left = pay_left if absent and not worked else deducted < posted
    if worked == left:
        return None
    what = (
        "a day is worked, yet the sick days deduct the whole pay"
        if worked
        else "no payable day is worked, yet part of the pay is left"
    )
    return CalculationIssue(
        code=QUOTA_MISMATCH,
        capability="sickness",
        message=(
            f"the sick days of {employed[0]:%B %Y} deduct {deducted} of the "
            f"{posted} units of the pay posted ({quota.method.value}): {what}; "
            "the CCNL data do not say how such a month is deducted"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
    )


def month_issues(
    events: tuple[WorkEvent, ...],
    terms: SicknessTerms,
    sick: frozenset[date],
    deducted: Decimal,
    *,
    absent: frozenset[date] = frozenset(),
    pay_left: bool = False,
    one_quota: bool = True,
) -> tuple[CalculationIssue, ...]:
    """Return the issues of the sick days of the run as a whole.

    Args:
        events: The events of the run.
        terms: What the run pays sickness with.
        sick: The sick days within the comporto the run paid.
        deducted: Units of the monthly pay they deducted.
        absent: Days of the other suspensions and of the unpaid absences
            deducted at the CCNL quota.
        pay_left: Whether the absences of the month together leave some of its
            pay.
        one_quota: Whether the CCNL divides the month of a sickness and of an
            absence alike.

    Returns:
        The quota mismatch and the unpaid absence issues that hold.
    """
    employed, quota = terms.employed, terms.quota
    if not sick or employed is None or quota is None:
        return ()
    issues: list[CalculationIssue] = []
    mismatch = (
        None
        if terms.paid_by_the_hour
        else _quota_issue(employed, quota, sick, deducted, absent, pay_left)
    )
    if mismatch is not None:
        issues.append(mismatch)
    if any(
        isinstance(e, AbsenceEvent) and (e.hourly_rate is not None or not one_quota)
        for e in events
    ):
        issues.append(
            CalculationIssue(
                code=WITH_UNPAID_ABSENCE,
                capability="sickness",
                message=(
                    "the run deducts sick days at the CCNL daily quota and an "
                    "unpaid absence at the hourly rate given or at another "
                    "quota: together they do not count the days of the month "
                    "on one rule"
                ),
                status=CalculationStatus.PROVISIONAL,
                cause=IssueCause.CONDITION,
            )
        )
    return tuple(issues)
