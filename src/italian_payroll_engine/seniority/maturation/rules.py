"""Increments priced at the amount in force when each one matured.

A CCNL may price an increment on the table "in vigore al momento della
maturazione dello scatto" (Multiservizi art. 22) and keep that amount at
the later renewals.  The month each increment started to be paid follows
from the months of service of the run: the run counts the months completed
by the first day of its month, so the increment due from ``first`` months
started ``months - first`` months before the competence month.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.seniority.inputs import SeniorityFact

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.seniority.definitions.models import (
        HeldSteps,
        RaisedMaximum,
    )
    from italian_payroll_engine.seniority.maturation.models import JanuaryCycle
    from italian_payroll_engine.seniority.models import StepTiming

__all__ = [
    "held_amount",
    "matured_amount",
    "next_january_months",
    "with_legacy_cycle",
]


def with_legacy_cycle(ccnl: CCNL, applies: bool | None) -> CCNL:
    """Select the increment cycle of a legacy employer when stated.

    Returns:
        The contract with its legacy cycle in force when one is configured
        and the employer belongs to the legacy section, otherwise unchanged.
    """
    params = ccnl.parameters
    rules = params.seniority_increments
    if applies is not True or rules.legacy_cycle is None:
        return ccnl
    rules = rules.model_copy(update={"january_cycle": rules.legacy_cycle})
    return ccnl.model_copy(
        update={"parameters": params.model_copy(update={"seniority_increments": rules})}
    )


def step_service_date(
    pay: date, timing: StepTiming, ended_on: date | None = None
) -> date:
    """Find the last maturation date that can be paid in the pay month.

    Returns:
        The first day for the usual clock. For a remaining-days or same-month
        rule, the calendar cutoff, no later than the last day of employment.
    """
    if timing == "next_month":
        return pay.replace(day=1)
    if timing == "half_month":
        if ended_on is not None and ended_on < pay.replace(day=16):
            return min(ended_on, pay.replace(day=1) - timedelta(days=1))
        return pay.replace(day=15)
    last = monthrange(pay.year, pay.month)[1]
    if isinstance(timing, int):
        last = max(1, last - timing - 1)
    cutoff = pay.replace(day=last)
    return cutoff if ended_on is None else min(cutoff, ended_on)


def step_month(pay: date, anchor: date, ended_on: date | None = None) -> date:
    """Find the calendar month the same-month clock can count through.

    Returns:
        The first of the pay month, or the last eligible month for a leaver.
        An anniversary absent from a short month falls on its last day.
    """
    cutoff = step_service_date(pay, "same_month", ended_on)
    first = cutoff.replace(day=1)
    if cutoff.day < min(anchor.day, monthrange(cutoff.year, cutoff.month)[1]):
        return date.fromordinal(max(1, first.toordinal() - 1)).replace(day=1)
    return first


def seniority_months_at(
    fact: SeniorityFact | None,
    competence: date,
    timing: StepTiming = "next_month",
    ended_on: date | None = None,
) -> int | None:
    """Age service in a run's month, optionally to its step cutoff.

    Returns:
        The recognised months, zero for a hire month, or None without a fact.
    """
    if fact is None:
        return None
    if timing in {"same_month", "maturation_day"}:
        month = step_month(competence, fact.as_of, ended_on)
        return (
            replace(fact, as_of=fact.as_of.replace(day=1)).service_months_on(month) or 0
        )
    months = fact.months_in_month(competence.year, competence.month)
    if timing == "next_month":
        return months
    return fact.service_months_on(step_service_date(competence, timing, ended_on)) or 0


def next_january_months(
    fact: SeniorityFact,
    pay: date,
    adjusted: int,
    *,
    cycle: JanuaryCycle | None = None,
    cadence_months: int = 12,
) -> int:
    """Keep only adjusted service earned before the current calendar year.

    The adjustment has already been applied to ``adjusted``. A threshold
    attained on 1 January is not earned by the preceding 31 December.

    Returns:
        Eligible adjusted months at the previous year end, at least zero.
    """
    if cycle is not None:
        return _fixed_cycle_months(fact, pay, adjusted, cycle, cadence_months)
    first = date(pay.year, pay.month, 1)
    last = date(pay.year - 1, 12, 31)
    now = fact.service_months_on(first) or 0
    before = fact.service_months_on(last) or 0
    return max(0, adjusted - (now - before))


def _fixed_cycle_months(
    fact: SeniorityFact,
    pay: date,
    adjusted: int,
    cycle: JanuaryCycle,
    cadence_months: int,
) -> int:
    """Settle the previous whole cycle, with calendar-month hire credit.

    Returns:
        Months credited at the latest reached cycle boundary, at least zero.
    """
    elapsed = (pay.year - cycle.anchor_year) * 12 + pay.month - cycle.anchor_month
    if elapsed < 0:
        return 0
    boundary = _months_before(pay, elapsed % cadence_months)
    before = fact.service_months_on(boundary)
    if before is None:
        return 0
    now = fact.service_months_on(pay.replace(day=1)) or 0
    origin = _months_before(fact.as_of, fact.months)
    remaining = monthrange(origin.year, origin.month)[1] - fact.as_of.day + 1
    rounded = int(fact.as_of.day != 1 and remaining >= 15)
    return max(0, adjusted - (now - before) + rounded)


def cycle_paid_months(
    cycle: JanuaryCycle, months: int, cadence: int, maximum: int
) -> int:
    """Cap the credited months according to the contractual maximum.

    Returns:
        The months priced at one cadence's fraction of the full step rate.
    """
    whole, part = divmod(months, cadence)
    if cycle.partial_counts_as_step and part:
        return max(0, min(whole, maximum - 1) * cadence + part)
    return min(months, maximum * cadence)


def _months_before(day: date, months: int) -> date:
    """Return the first day of the month ``months`` before the month of ``day``.

    Returns:
        The first day of that month.
    """
    index = day.year * 12 + day.month - 1 - months
    return date(index // 12, index % 12 + 1, 1)


def matured_amount(
    series: TimeSeries,
    count: int,
    as_of: date,
    *,
    seniority_months: int,
    first_cadence: int,
    cadence: int,
    raised: RaisedMaximum | None = None,
) -> Decimal:
    """Return ``count`` increments, each at the amount of its own month.

    Args:
        series: Amount of one increment over time.
        count: Increments due on the run.
        as_of: Competence date of the run.
        seniority_months: Months of service the run counts.
        first_cadence: Months of service of the first increment.
        cadence: Months between two increments.
        raised: The day an older maximum was raised, if the CCNL says it.

    Returns:
        The sum of the amounts in force on the first day of the month each
        increment started; one matured before the series starts takes the
        first amount of the series.
    """
    start = series.periods[0].valid_from
    total = Decimal(0)
    for index in range(count):
        due_at = first_cadence + index * cadence
        day = max(_months_before(as_of, seniority_months - due_at), start)
        if raised is not None and index >= raised.previous_count:
            day = max(day, raised.raised_on)
        total += series.value_at(day)
    return money(total)


def held_amount(
    series: TimeSeries,
    count: int,
    as_of: date,
    *,
    seniority_months: int,
    first_cadence: int,
    cadence: int,
    held: HeldSteps,
) -> Decimal:
    """Return ``count`` increments, those matured by a day at the amount of then.

    An increment is paid from the month after the one it matures in: one that
    matured by ``held.matured_until`` started by the day after it.

    Args:
        series: Amount of one increment over time.
        count: Increments due on the run.
        as_of: Competence date of the run.
        seniority_months: Months of service the run counts.
        first_cadence: Months of service of the first increment.
        cadence: Months between two increments.
        held: The day and the length of service of the clause.

    Returns:
        The amount in force on ``held.matured_until`` for the increments matured
        by then, the one of the run for the others, and for all of them from
        ``held.until_months`` of service.
    """
    current = series.value_at(as_of)
    if seniority_months >= held.until_months or as_of <= held.matured_until:
        return money(current * count)
    last_start = held.matured_until + timedelta(days=1)
    kept = sum(
        _months_before(as_of, seniority_months - first_cadence - index * cadence)
        <= last_start
        for index in range(count)
    )
    before = series.value_at(held.matured_until)
    return money(before * kept + current * (count - kept))
