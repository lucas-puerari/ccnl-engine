"""How much of the pay of a month its unpaid absences may deduct.

A daily quota divides the month by a fixed number of days (22, 25, 26, 30)
or hours, and the calendar rarely agrees with it.  Three rules close the gap:

- the absences without pay (``AbsenceEvent.no_pay_due``) that together cover
  every payable day of the employed month deduct the whole pay of the month,
  whatever the divisor: no divisor is needed when nothing is due.  The pay
  holds the allowances no daily quota counts too: a clause that keeps one out
  of the other institutes (Logistica EDR of 2021) does not owe it in a month
  without any pay, as Chimica art. 15 B 2 says of its own ("salvo i casi che
  non comportino alcuna retribuzione").  A holiday the month still pays (on a
  Sunday, or a Saturday off) keeps them, and one a clause owes all the same is
  marked ``Allowance.owed_without_pay``;
- in a month almost empty the days left are paid one quota each
  (:func:`deduction_limit`).  At 1/22, 22 days of absence out of 23 would
  otherwise deduct everything, the day worked included;
- the deduction is never above the pay.

The second rule is the reading of the engine, modelled on the clause of one
CCNL (Attività minerarie operai art. 9 c. 5: "si procede alla
corresponsione delle quote giornaliere corrispondenti alle presenze, quando
queste non raggiungono metà mese").  An absence of up to half of the month is
not touched: each day deducts its quota.

It gives way to a clause of one quota for each day of absence
(``AbsenceRules.quota_per_absent_day``).  Turismo art. 150 c. 2 holds the
twenty-sixth good "ivi compresi i casi di trattenuta per assenze non
retribuite"; Commercio art. 214 applies it "in tutti i casi", withheld or
paid, and art. 239 deducts "tante quote giornaliere [...] quante sono le
giornate di assenza".  The clause prices a day of absence and does not speak
of the day worked: that a month with one, or with a day the employer owes (the
day of an injury), keeps one quota is the reading of the engine, from the law
(art. 36 Cost., art. 2094 c.c.).

Beside a sickness or another suspension with its own pay the three hold for
the leaves without employer pay together, parental and extraordinary leaves
included (:mod:`italian_payroll_engine.absence.month.room.services`); the allowances no
daily quota counts then stay.

Limits:

- in a month with fewer payable days than the divisor the days left are paid
  more than their quota (February 2026 has 24 Mondays to Saturdays: 23 days
  of absence leave 3/26 for the one day worked, 24 leave nothing);
- with two payable days or more over the divisor (a week of six days at 1/22
  in a month of 24 days or more), between half and about two thirds of the
  month the days worked are paid a little less than one quota each, never
  less than the quotas alone would leave: 14 days of absence of 27 leave nine
  quotas for 13 days worked;
- a CCNL that deducts each hour not worked (Chimica art. 20, Terme art. 35)
  keeps one hourly quota for each hour worked, the day being its
  ``daily_hours``: the 184 hours of July are over the 173 of the month, and 22
  days off would leave nothing for the one worked.  The clauses price the hours
  lost and do not say the hours worked are unpaid; the letter of the clause
  alone, the other reading, leaves what the hours lost do not take;
- the hours a daily divisor deducts at the hourly quota (Logistica art. 61
  c. 3) come on top of the days
  (:mod:`~italian_payroll_engine.absence.month.limit.rules`);
- a part-timer deducted by the hour, or on a vertical pattern, has only the pay
  as limit: the day is another.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.policies import stated_rules
from italian_payroll_engine.compensation.proration.rules import payable_days
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.hourly.components.rules import in_kind

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "deduction_limit",
    "month_in_kind",
    "month_method",
    "month_pay",
    "outside_tfr",
    "paid_quotas",
    "payable",
    "shares",
    "span_days",
    "week_of_five",
    "whole_month_pay",
]

_ZERO = Decimal(0)
_SIX_DAYS = 6
_FRIDAY = 4
_WEEK = 5


def span_days(first: date, last: date) -> tuple[date, ...]:
    """List the calendar days of a span.

    Returns:
        The days from ``first`` to ``last``, both included.
    """
    return tuple(first + timedelta(days=n) for n in range((last - first).days + 1))


def payable(
    days: Iterable[date], method: DailyDivisorMethod, week_days: int | None
) -> int:
    """Return how many of ``days`` the divisor of ``method`` counts.

    Args:
        days: Calendar days.
        method: Daily divisor method of the CCNL.
        week_days: Days of the full-time week, when stated.

    Returns:
        The days :func:`payable_days` counts; Mondays to Saturdays too for a
        stated week of six days under a divisor of 22.
    """
    if week_days == _SIX_DAYS and method is DailyDivisorMethod.BY_22:
        method = DailyDivisorMethod.BY_26
    return sum(payable_days(method, day, day) for day in days)


def month_method(
    method: DailyDivisorMethod | None, week_days: int | None
) -> DailyDivisorMethod:
    """Return the method whose days a month without pay must cover.

    Args:
        method: Verified daily divisor method of the CCNL, ``None`` without.
        week_days: Days of the full-time week, when stated.

    Returns:
        ``method``; the Mondays to Saturdays of ``by_26`` for a CCNL without
        a verified one and for a stated week of six days, except for the
        calendar days of ``by_30``.
    """
    if method is DailyDivisorMethod.BY_30:
        return method
    if method is None or week_days == _SIX_DAYS:
        return DailyDivisorMethod.BY_26
    return method


def deduction_limit(
    pay: Decimal,
    quota: Decimal,
    left: Decimal | int,
    month: Decimal | int,
    out: Decimal | int = 0,
) -> Decimal:
    """Return the most the absences of a month deduct.

    Args:
        pay: Pay of the month the absences reduce.
        quota: Pay of one payable day.
        left: Payable days no absence covers.
        month: Payable days of the employed span of the month.
        out: Payable days out of the employment that ``pay`` has lost already
            (``AbsenceRules.part_month_less_hours``): they take their part of
            the half, as an absence of the same days would.

    Returns:
        ``pay`` less one quota per day left, never less than the quotas of
        half of the month nor more than ``pay``: an absence up to half
        deducts all its quotas, and the deduction never falls as it grows.
    """
    half = max((month + out) // 2 - out, 0)
    return min(pay, max(pay - left * quota, half * quota))


def paid_quotas(
    left: Decimal | int, *, per_day: bool, one: Decimal | int = 1
) -> Decimal | int:
    """Return how many daily quotas the absences of a month leave at least.

    Args:
        left: Payable days no absence covers.
        per_day: Whether a clause deducts one quota for each day of absence.
        one: The quota left under the clause, in days of ``left``.

    Returns:
        ``left``; ``one`` under the clause, none without a day left.
    """
    return min(left, one) if per_day else left


def shares(total: Decimal, weights: tuple[Decimal, ...]) -> tuple[Decimal, ...]:
    """Split ``total`` by ``weights``, to the cent.

    Returns:
        One amount per weight; the heaviest takes the cents left, so the
        amounts add up to ``total``.
    """
    weight = sum(weights, Decimal(0))
    parts = [money(total * w / weight) for w in weights]
    parts[weights.index(max(weights))] += total - sum(parts, Decimal(0))
    return tuple(parts)


def week_of_five(event: AbsenceEvent, last: date) -> int | None:
    """Return the days of ``event`` in weeks of six, when it counts five.

    Args:
        event: An unpaid absence.
        last: Last employed day of the month: a Saturday after it is of
            another run, or of none.

    Returns:
        The Mondays to Saturdays of an absence that covers a whole Monday to
        Friday and states only its Mondays to Fridays, the Saturday after a
        last Friday included; ``None`` for any other absence.
    """
    days = event.days
    weekdays = [day for day in days if day.weekday() <= _FRIDAY]
    whole = any(day.weekday() == 0 and (days[-1] - day).days >= _FRIDAY for day in days)
    if not whole or event.working_days != len(weekdays):
        return None
    saturdays = sum(1 for day in days if day.weekday() == _WEEK)
    after = days[-1].weekday() == _FRIDAY and days[-1] < last
    six = len(weekdays) + saturdays + after
    return six if six > len(weekdays) else None


def _lost(terms: HourlyTerms) -> list[tuple[Allowance, Decimal]]:
    """Return the cash allowances a month without pay loses.

    Returns:
        Those the daily quotas count (including service-prorated allowances)
        and, when no holiday is paid by itself (``HourlyTerms.holiday_paid``),
        the others too, less those still owed (``Allowance.owed_without_pay``).
    """
    chain = terms.pay_chain
    pairs = () if chain is None else chain.allowances
    supplements = terms.supplements
    named = None if supplements is None else supplements.hourly_base_allowances
    if named is not None:
        rules = stated_rules(terms)
        service = () if rules is None else rules.service_prorated_allowances
        lost = set(named).union(service)
        return [
            (a, v)
            for a, v in pairs
            if not a.in_kind and (a.individual or a.code in lost)
        ]
    return [
        (a, v)
        for a, v in pairs
        if not a.in_kind
        and (a.absence_relevant or not (terms.holiday_paid or a.owed_without_pay))
    ]


def whole_month_pay(terms: HourlyTerms) -> Decimal:
    """Return the pay a month without a day paid loses.

    Returns:
        The base, the seniority and the allowances of the run it loses.
    """
    chain = terms.pay_chain
    if chain is None:
        return _ZERO
    lost = sum((v for _, v in _lost(terms)), _ZERO)
    return money(chain.base + chain.seniority + lost)


def outside_tfr(terms: HourlyTerms) -> Decimal:
    """Return the part of :func:`whole_month_pay` that is not in the TFR base.

    Returns:
        The allowances it holds with ``Allowance.tfr_relevant`` false and the
        seniority a closed list leaves out.
    """
    chain = terms.pay_chain
    steps = _ZERO if chain is None else chain.seniority * chain.seniority_outside_tfr
    return money(sum((v for a, v in _lost(terms) if not a.tfr_relevant), steps))


def month_pay(terms: HourlyTerms) -> Decimal:
    """Return the pay of the run the absences reduce.

    Returns:
        The base, the seniority and the cash allowances of the pay chain of
        the run, a partly employed month already prorated; the allowances
        no daily quota counts (``Allowance.absence_relevant`` false, the
        Logistica EDR of 2021) stay out.
    """
    chain = terms.pay_chain
    if chain is None:
        return _ZERO
    return money(chain.base + chain.seniority + chain.absence_total)


def month_in_kind(terms: HourlyTerms) -> Decimal:
    """Return the monthly value of the benefits in kind of the global pay.

    Returns:
        The board and lodging of a live-in domestic worker, zero without.
    """
    return sum(in_kind(terms.pay_chain).values(), _ZERO)
