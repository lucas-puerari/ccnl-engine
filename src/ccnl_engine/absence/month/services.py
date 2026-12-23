"""The unpaid absences of a run, deducted against the pay of the month.

:func:`month_deductions` reads all of them before the first is posted, and
:func:`priced_absence` returns each as deducted.  Only the absences without
the caller's ``hourly_rate`` are considered: an amount the caller states is
posted as stated, and rejected when it exceeds the pay.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.month.models import MonthDeduction
from ccnl_engine.absence.month.policies import five_day_notice
from ccnl_engine.absence.month.rules import (
    deduction_limit,
    month_in_kind,
    month_method,
    month_pay,
    outside_tfr,
    payable,
    shares,
    span_days,
    whole_month_pay,
)
from ccnl_engine.absence.policies import (
    DAILY_DIVISORS,
    RULE_PATH,
    absence_decision,
    paid_share_of,
    resolve_absence,
    unpaid_part,
    verified_rules,
)
from ccnl_engine.compensation.proration.rules import month_working_days
from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.types import present
from ccnl_engine.working_time.hourly.components import SENIORITY

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from ccnl_engine.absence.policies import AbsenceQuota
    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "REST_OF_MONTH_ABSENCE",
    "WHOLE_MONTH_ABSENCE",
    "month_deductions",
    "nothing_left",
    "priced_absence",
]

#: Reason of the decision of a month wholly covered by absences without pay.
WHOLE_MONTH_ABSENCE = "whole_month_without_pay"
#: The same beside a sickness or another suspension: the absences take the rest.
REST_OF_MONTH_ABSENCE = "rest_of_month_without_pay"
_ZERO = Decimal(0)
type _Derived = dict[int, AbsenceEvent]


def _whole_month(
    derived: _Derived, terms: HourlyTerms, month: tuple[date, ...]
) -> dict[int, MonthDeduction]:
    """Return the deductions of the absences that together cover the month.

    Returns:
        The pay of the month (:func:`~ccnl_engine.absence.month.rules.whole_month_pay`)
        shared by the days of each absence with ``no_pay_due`` and no
        share paid by the employer (``AbsenceRules.paid_reasons``); empty when
        a payable day of ``month`` is in none of them.  A Sunday left out, or
        a Saturday the divisor does not count, is no payable day; a holiday
        on a weekday is.
    """
    unpaid = {
        i: tuple(day for day in event.days if day in month)
        for i, event in derived.items()
        if event.no_pay_due and not paid_share_of(event, terms)
    }
    covered = {day for days in unpaid.values() for day in days}
    rules = verified_rules(terms, month[0])
    method = month_method(
        None if isinstance(rules, str) else rules.daily_divisor_method,
        terms.full_time_week_days,
    )
    if not unpaid or payable(set(month) - covered, method, None):
        return {}
    days = tuple(Decimal(len(days)) for days in unpaid.values())
    pay = whole_month_pay(terms)
    amounts = (pay, month_in_kind(terms), outside_tfr(terms))
    parts = zip(*(shares(amount, days) for amount in amounts), strict=True)
    return {
        i: MonthDeduction(cash, True, pay, 0, in_kind=kind, outside_tfr=outside)
        for i, (cash, kind, outside) in zip(unpaid, parts, strict=True)
    }


def _quota_pay(quota: AbsenceQuota, terms: HourlyTerms) -> Decimal:
    """Return the pay of the run the quotas of the CCNL divide.

    The quota base can leave out an allowance the month pays (Logistica
    maneggio denaro), which then pays no day worked, or count a benefit in
    kind (the board of a live-in domestic worker), which is no cash.

    Returns:
        The elements of the quota base in the pay chain of the run.
    """
    chain = present(terms.pay_chain)
    codes = {code for code, _ in quota.base.components}
    paid = sum((v for a, v in chain.allowances if a.code in codes), chain.base)
    return paid + (chain.seniority if SENIORITY in codes else _ZERO)


def _day_quota(
    quota: AbsenceQuota, method: DailyDivisorMethod, terms: HourlyTerms, day: date
) -> Decimal:
    """Return the pay of one payable day the limit leaves to a day worked.

    Returns:
        The daily quota; zero for a CCNL that deducts "ogni ora non lavorata"
        (Chimica art. 20) and for a part-time worker, whose day is not the
        day of the full-time quota: the pay alone limits them.
    """
    if method is DailyDivisorMethod.BY_HOURLY or terms.part_time:
        return _ZERO
    if method is DailyDivisorMethod.BY_MONTH_HOURS:
        return quota.base.monthly / month_working_days(day)
    return quota.base.monthly / DAILY_DIVISORS[method]


def _by_quota(
    derived: _Derived,
    terms: HourlyTerms,
    month: tuple[date, ...],
    pay: Decimal,
    absent: frozenset[date],
) -> dict[int, MonthDeduction]:
    """Return the deductions the quotas of the CCNL do not settle alone.

    Returns:
        Every absence, with its amount when together they exceed what the
        month allows (:func:`deduction_limit`); empty when the quotas hold
        and no notice is due.
    """
    first = next(iter(derived.values())).event_date
    quotas = {i: resolve_absence(event, terms) for i, event in derived.items()}
    rules = verified_rules(terms, first)
    if isinstance(rules, str):  # pragma: no cover - resolve_absence rejected it
        return {}
    method = rules.daily_divisor_method
    left = payable(set(month) - absent, method, terms.full_time_week_days)
    of_month = payable(month, method, terms.full_time_week_days)
    one = next(iter(quotas.values()))
    divided = _quota_pay(one, terms)
    per_day = rules.quota_per_absent_day
    day = _ZERO if per_day else _day_quota(one, method, terms, first)

    def limit_with(more: int) -> Decimal:
        return min(money(deduction_limit(divided, day, left - more, of_month)), pay)

    limit = limit_with(0)
    amounts = tuple(
        money(q.amount * (1 - paid_share_of(derived[i], terms)))
        for i, q in quotas.items()
    )
    over = sum(amounts, _ZERO) > limit
    notices = five_day_notice(derived, quotas, limit_with, month[-1])
    if not over and not notices:
        return {}
    if not over:
        return {
            i: MonthDeduction(None, False, divided, left, notice=notice)
            for i, notice in notices.items()
        }
    kind = money(month_in_kind(terms) * limit / pay)
    parts = zip(shares(limit, amounts), shares(kind, amounts), strict=True)
    return {
        i: MonthDeduction(part, False, divided, left, in_kind, notices.get(i))
        for i, (part, in_kind) in zip(quotas, parts, strict=True)
    }


def month_deductions(
    events: tuple[object, ...], terms: HourlyTerms
) -> Mapping[int, MonthDeduction]:
    """Return what the absences of a run deduct when their quotas do not settle it.

    Args:
        events: The events of the run.
        terms: The hourly terms of the run, with the employed span.

    Returns:
        By position in ``events``, the deductions of a month without any
        work or pay, those the pay of the month limits, and the notice on a
        week of five days; nothing for an absence deducted at its quota.
    """
    absences = {i: e for i, e in enumerate(events) if isinstance(e, AbsenceEvent)}
    derived = {i: e for i, e in absences.items() if e.hourly_rate is None}
    pay = month_pay(terms)
    if not derived or terms.employed is None or pay <= _ZERO:
        return {}
    month = span_days(*terms.employed)
    whole = _whole_month(derived, terms, month)
    rest = {i: event for i, event in derived.items() if i not in whole}
    if whole or not rest:
        return whole
    absent = frozenset(day for event in absences.values() for day in event.days)
    return _by_quota(rest, terms, month, pay, absent)


def month_without_pay(events: tuple[object, ...], terms: HourlyTerms) -> bool:
    """Whether every event is an absence and together they leave no pay.

    Returns:
        True when the pay of the month is deducted whole, no quota applied.
    """
    absences = {
        i: event
        for i, event in enumerate(events)
        if isinstance(event, AbsenceEvent) and event.hourly_rate is None
    }
    if terms.employed is None or len(absences) != len(events):
        return False
    month = span_days(*terms.employed)
    return bool(_whole_month(absences, terms, month))


def _month_decision(
    event: AbsenceEvent, terms: HourlyTerms, found: MonthDeduction, gross: Decimal
) -> CalculationDecision:
    """Return the decision of an absence the month of the run settles.

    Returns:
        An ``absence`` decision; it cites no clause for a month without work
        or pay, which is not divided, so no quota applies.
    """
    if found.whole_month:
        return CalculationDecision(
            capability="absence",
            status=CalculationStatus.FINAL,
            reason_code=REST_OF_MONTH_ABSENCE if found.rest else WHOLE_MONTH_ABSENCE,
            rule=terms.rule_of(RULE_PATH),
            rule_version=terms.version,
            inputs={"no_pay_due": "true", "month_pay": found.month_pay},
            amount=gross,
        )
    decision = absence_decision(resolve_absence(event, terms), terms, gross)
    limit = {"month_pay": found.month_pay, "days_left": Decimal(found.days_left)}
    return replace(decision, inputs={**decision.inputs, **limit})


def nothing_left(event: AbsenceEvent, terms: HourlyTerms) -> CalculationDecision | None:
    """Return the decision of an absence that has no pay left to deduct.

    The other suspensions of the month already deduct all of it (sick on 26
    of the 27 working days of a month at 1/26, absent on the last).

    Returns:
        The decision at zero, ``None`` for an absence that deducts.
    """
    found = terms.deduction
    if event.hourly_rate is not None or found is None or found.amount != _ZERO:
        return None
    return _month_decision(event, terms, found, _ZERO)


def priced_absence(
    event: AbsenceEvent, terms: HourlyTerms
) -> tuple[AbsenceEvent, tuple[CalculationDecision, ...], tuple[CalculationIssue, ...]]:
    """Return ``event`` with the rate it is deducted at.

    Args:
        event: An unpaid absence of the run.
        terms: The terms of the run, with the ``deduction`` of the event.

    Returns:
        The event, its decision (none for the caller's rate) and its notice.
    """
    if event.hourly_rate is not None:
        return unpaid_part(event, terms, event.hourly_rate), (), ()
    found = terms.deduction
    notices = () if found is None or found.notice is None else (found.notice,)
    if found is not None and found.amount is not None:
        settled = replace(event, hourly_rate=found.amount / event.hours)
        gross = -money(event.hours * present(settled.hourly_rate))
        return settled, (_month_decision(event, terms, found, gross),), notices
    quota = resolve_absence(event, terms)
    paid = unpaid_part(event, terms, quota.hourly_rate)
    gross = -money(paid.hours * present(paid.hourly_rate))
    return paid, (absence_decision(quota, terms, gross),), notices
