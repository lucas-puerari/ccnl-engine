"""The unpaid absences of a run, deducted against the pay of the month.

:func:`month_deductions` reads all of them before the first is posted, and
:func:`priced_absence` returns each as deducted.  An amount the caller states
(``hourly_rate``) is posted as stated, and rejected when it exceeds the pay.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.criminal.rules import named, price
from italian_payroll_engine.absence.day.notices import declared_day_notices
from italian_payroll_engine.absence.decision.rules import absence_decision
from italian_payroll_engine.absence.hour.services import hour_notices
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.public.child.rules import other_absence
from italian_payroll_engine.absence.month.limit.services import OnItsDays, month_limit
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.month.policies import five_day_notice
from italian_payroll_engine.absence.month.room.rules import held_days
from italian_payroll_engine.absence.month.rules import (
    month_in_kind,
    month_method,
    month_pay,
    outside_tfr,
    payable,
    shares,
    span_days,
    whole_month_pay,
)
from italian_payroll_engine.absence.named.rules import paid_share_of, unpaid_part
from italian_payroll_engine.absence.part_time.hours.rules import hours_notices
from italian_payroll_engine.absence.part_time.rules import absence_notices
from italian_payroll_engine.absence.policies import (
    RULE_PATH,
    applied_rules,
    resolve_absence,
    verified_rules,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.components.rules import SENIORITY

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.absence.policies import AbsenceQuota
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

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
        The pay of the month
        (:func:`~italian_payroll_engine.absence.month.rules.whole_month_pay`)
        shared by the days of each absence with ``no_pay_due`` and no
        share paid by the employer (``AbsenceRules.reasons``); empty when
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


def _by_quota(
    derived: _Derived,
    terms: HourlyTerms,
    month: tuple[date, ...],
    pay: Decimal,
    absent: frozenset[date],
    on_its_days: OnItsDays,
) -> dict[int, MonthDeduction]:
    """Return the deductions the quotas of the CCNL do not settle alone.

    Returns:
        Every absence, with its amount above the limit; empty when none.
    """
    own = {i: on_its_days(event) for i, event in derived.items()}
    quotas = {i: resolve_absence(event, own[i]) for i, event in derived.items()}
    first = next(iter(derived.values()))
    rules = applied_rules(first, terms)
    if isinstance(rules, str):  # pragma: no cover - resolve_absence rejected it
        return {}
    of_run = {i: resolve_absence(event, terms) for i, event in derived.items()}
    # A strike can divide less than the other absences: the month pays them all.
    widest = max(of_run, key=lambda i: _quota_pay(of_run[i], terms))
    divided = _quota_pay(of_run[widest], terms)
    amounts = tuple(
        money(q.amount * (1 - paid_share_of(derived[i], own[i])))
        for i, q in quotas.items()
    )
    total = sum(amounts, _ZERO)
    most = month_limit(
        derived.values(),
        amounts,
        terms,
        rules,
        month,
        absent,
        widest=derived[widest],
        rate=of_run[widest].hourly_rate,
        divided=divided,
        cap=pay,
        on_its_days=on_its_days,
    )
    limit = most.amount()
    over = total > limit
    notices = five_day_notice(derived, quotas, most.amount, month[-1])
    notices |= hours_notices(derived, terms, total, divided)
    if not over and not notices:
        return {}
    if not over:
        return {
            i: MonthDeduction(None, False, divided, most.left, notice=notice)
            for i, notice in notices.items()
        }
    kind = money(month_in_kind(terms) * limit / pay)
    parts = zip(shares(limit, amounts), shares(kind, amounts), strict=True)
    return {
        i: MonthDeduction(part, False, divided, most.left, in_kind, notices.get(i))
        for i, (part, in_kind) in zip(quotas, parts, strict=True)
    }


def month_deductions(
    events: tuple[object, ...], terms: HourlyTerms, on_its_days: OnItsDays
) -> Mapping[int, MonthDeduction]:
    """Return what the absences of a run deduct when their quotas do not settle it.

    Args:
        events: The events of the run.
        terms: The hourly terms of the run, with the employed span.
        on_its_days: The terms of the days of an absence, whose quota it is.

    Returns:
        By position in ``events``, the deductions of a month without any work
        or pay, those the pay limits, and the notice on a week of five days.
    """
    absences = {i: e for i, e in enumerate(events) if other_absence(e, terms.ccnl)}
    derived = {
        i: e
        for i, e in absences.items()
        if e.hourly_rate is None and not named(e, terms)
    }
    pay = month_pay(terms)
    if not derived or terms.employed is None or pay <= _ZERO:
        return {}
    month = span_days(*terms.employed)
    whole = _whole_month(derived, terms, month)
    rest = {i: event for i, event in derived.items() if i not in whole}
    if whole or not rest:
        return whole
    absent = frozenset(day for event in absences.values() for day in held_days(event))
    return _by_quota(rest, terms, month, pay, absent, on_its_days)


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
    of the 27 working days of a month at 1/26, absent on the last), or another
    absence holds whole the days its hours are on.

    Returns:
        The decision at zero, ``None`` for an absence that deducts.
    """
    if event.hourly_rate is not None or named(event, terms):
        return None
    found = terms.deduction
    if found is not None and found.amount is not None:
        return None if found.amount else _month_decision(event, terms, found, _ZERO)
    quota = resolve_absence(event, terms)
    return None if quota.hourly_rate else absence_decision(quota, terms, _ZERO)


def priced_absence(
    event: AbsenceEvent, terms: HourlyTerms
) -> tuple[AbsenceEvent, tuple[CalculationDecision, ...], tuple[CalculationIssue, ...]]:
    """Return ``event`` with the rate it is deducted at.

    Args:
        event: An unpaid absence of the run.
        terms: The terms of the run, with the ``deduction`` of the event.

    Returns:
        The event, its decision (none for the caller's rate) and its notices.
    """
    if named(event, terms):
        return price(event, terms)
    if event.hourly_rate is not None:
        return unpaid_part(event, terms, event.hourly_rate), (), ()
    found = terms.deduction
    notices = (
        *absence_notices(event, terms),
        *hour_notices(event, terms),
        *declared_day_notices(event, terms),
    )
    if found is not None and found.amount is not None:
        settled = replace(event, hourly_rate=found.amount / event.hours)
        gross = -money(event.hours * present(settled.hourly_rate))
        return settled, (_month_decision(event, terms, found, gross),), notices
    quota = resolve_absence(event, terms)
    paid = unpaid_part(event, terms, quota.hourly_rate)
    gross = -money(paid.hours * present(paid.hourly_rate))
    return paid, (absence_decision(quota, terms, gross),), notices
