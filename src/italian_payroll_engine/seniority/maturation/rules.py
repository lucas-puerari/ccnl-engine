"""Increments priced at the amount in force when each one matured.

A CCNL may price an increment on the table "in vigore al momento della
maturazione dello scatto" (Multiservizi art. 22) and keep that amount at
the later renewals.  The month each increment started to be paid follows
from the months of service of the run: the run counts the months completed
by the first day of its month, so the increment due from ``first`` months
started ``months - first`` months before the competence month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.seniority.inputs import SeniorityFact

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.seniority.definitions.models import RaisedMaximum

__all__ = ["matured_amount", "next_january_months"]


def next_january_months(fact: SeniorityFact, pay: date, adjusted: int) -> int:
    """Keep only adjusted service earned before the current calendar year.

    The adjustment has already been applied to ``adjusted``. A threshold
    attained on 1 January is not earned by the preceding 31 December.

    Returns:
        Eligible adjusted months at the previous year end, at least zero.
    """
    first = date(pay.year, pay.month, 1)
    last = date(pay.year - 1, 12, 31)
    now = fact.service_months_on(first) or 0
    before = fact.service_months_on(last) or 0
    return max(0, adjusted - (now - before))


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
