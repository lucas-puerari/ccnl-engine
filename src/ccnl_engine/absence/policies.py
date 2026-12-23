"""Deduction of an unpaid absence at the quota of the CCNL absence rule.

An absence without ``hourly_rate`` is deducted at the quota the CCNL absence
rule (``work_rules.absence_rules``) sets, from the monthly pay elements of
its hourly base (:mod:`~ccnl_engine.working_time.hourly.policies`):

- ``by_hourly``: each absent hour at ``monthly / hourly divisor`` (CCNL
  chimica art. 20 punto 3: "in ragione di 1/175 della retribuzione mensile
  per ogni ora non lavorata");
- ``by_22``, ``by_25``, ``by_26``, ``by_30``: each of the ``working_days``
  at ``monthly / days`` (CCNL Turismo art. 150: the 26th is valid "ivi
  compresi i casi di trattenuta per assenze non retribuite"; Vetro art. 28:
  "per determinare la quota giornaliera dello stipendio mensile si divide
  lo stipendio stesso per 25");
- ``by_month_hours``: each of the ``working_days`` at ``monthly`` over the
  Mondays to Fridays of the month (Unionchimica art. 24: "retribuzione
  mensile / ore lavorative del mese", the hours of a full day each).

The engine derives it only when the absence rule is ``verified``: a rule
taken by analogy (``derived``, the metalmeccanici read the 1/26 of a
festività falling on a Sunday) leaves the rate to the caller.  An absence of
hours under a daily rule is deducted at the hourly quota only when the rule
says so (``hours_at_hourly_quota``); otherwise it, and any absence of days of
a part-time worker under a daily rule (whose day is not a 26th of the
full-time month), are not derived either.  Every refusal names its reason.

A benefit in kind of the global pay is not cash the run paid: the deduction
leaves it out, and the days without pay take its value off the TFR base
(:func:`tfr_beside_deduction`).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.paid import paid_share
from ccnl_engine.compensation.proration.rules import month_working_days
from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.provenance.source.rule.models import ProvenanceStatus
from ccnl_engine.working_time.hourly.components import in_kind
from ccnl_engine.working_time.hourly.policies import BASE_PATH
from ccnl_engine.working_time.hourly.validators import Unstated, reject_underived

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.inputs import AbsenceEvent
    from ccnl_engine.absence.models import AbsenceRules
    from ccnl_engine.working_time.hourly.policies import HourlyBase, HourlyTerms

__all__ = [
    "ABSENCE_QUOTA_APPLIED",
    "DAILY_DIVISORS",
    "RULE_PATH",
    "AbsenceQuota",
    "absence_decision",
    "paid_share_of",
    "resolve_absence",
    "tfr_beside_deduction",
    "unpaid_part",
    "verified_rules",
]

#: Reason of the decision of an absence deducted at the CCNL quota.
ABSENCE_QUOTA_APPLIED = "ccnl_absence_quota_applied"
#: Path of the absence rule in a CCNL file.
RULE_PATH = "work_rules.absence_rules"
_FEATURE = "absence"
_WHOLE_MONTH = (
    "For a month without any work or pay state no_pay_due=True and every calendar "
    "day of the employed month, also a Saturday not worked on the 1st."
)
_FIELD = "AbsenceEvent.hourly_rate"
#: Days of one monthly pay of each daily method.
DAILY_DIVISORS = {
    DailyDivisorMethod.BY_22: Decimal(22),
    DailyDivisorMethod.BY_25: Decimal(25),
    DailyDivisorMethod.BY_26: Decimal(26),
    DailyDivisorMethod.BY_30: Decimal(30),
}


@dataclass(frozen=True)
class AbsenceQuota:
    """The deduction of an absence and what it is computed from.

    Attributes:
        amount: Amount deducted, positive, rounded to the cent.
        hourly_rate: Rate per absent hour that deducts ``amount``.
        method: Method of the CCNL absence rule.
        divisor: Hours (``by_hourly``) or days of one monthly pay.
        units: Absent hours or working days deducted.
        base: The hourly base whose monthly elements are divided.
    """

    amount: Decimal
    hourly_rate: Decimal
    method: DailyDivisorMethod
    divisor: Decimal
    units: Decimal
    base: HourlyBase


def _rules(terms: HourlyTerms) -> AbsenceRules | None:
    """Return the absence rule of the CCNL.

    Returns:
        The rule, ``None`` without a CCNL or without one in it.
    """
    work = None if terms.ccnl is None else terms.ccnl.work_rules
    return None if work is None else work.absence_rules


def verified_rules(terms: HourlyTerms, day: date) -> AbsenceRules | str:
    """Return the verified absence rule of the CCNL, or why not.

    Returns:
        The rule, or the reason it cannot be applied.
    """
    rules = _rules(terms)
    record = None if rules is None else rules.provenance
    if (
        rules is None
        or record is None
        or record.status is not ProvenanceStatus.VERIFIED
    ):
        status = "none" if record is None else record.status.value
        return (
            f"the CCNL ({terms.ruleset}) absence rule is not verified "
            f"(status {status}) on {day}"
        )
    return rules


def _units(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules
) -> tuple[Decimal, Decimal | None] | str | Unstated:
    """Return the units deducted and the days of a monthly pay, or why not.

    Returns:
        The hours and ``None`` for ``by_hourly`` (or an absence of hours
        under a daily rule deducting hours at the hourly quota), the working
        days and the divisor for a daily rule, or the reason the absence is
        not derived.
    """
    method = rules.daily_divisor_method
    if method is DailyDivisorMethod.BY_HOURLY:
        return event.hours, None
    days = (
        month_working_days(event.event_date)
        if method is DailyDivisorMethod.BY_MONTH_HOURS
        else DAILY_DIVISORS[method]
    )
    name = f"the CCNL ({terms.ruleset}) deducts an absence by {method.value}"
    if event.working_days is None and rules.hours_at_hourly_quota:
        return event.hours, None
    if event.working_days is None:
        return Unstated(
            "AbsenceEvent.working_days",
            f"{name} and AbsenceEvent.working_days is not stated",
        )
    if terms.part_time:
        return f"{name} and the day of a part-time worker is not such a quota"
    return Decimal(event.working_days), days


def tfr_beside_deduction(event: AbsenceEvent, terms: HourlyTerms) -> Decimal:
    """Return what an absence takes off the TFR base beside its deduction.

    Lavoro domestico art. 19 c. 6: "In caso di permesso non retribuito, non è
    dovuta l'indennità sostitutiva del vitto e dell'alloggio"; the TFR of
    art. 41 c. 1 counts that value among the pay received.  An absence of
    hours (``working_days`` not stated) leaves the board and lodging of its
    day where they are.

    Returns:
        The working days at the daily quota of the benefits in kind of the
        global pay, rounded, at most their monthly value; 0 without them,
        without whole days or when the CCNL divides the month otherwise.
        The part of the month (``HourlyTerms.deduction``) when the month
        settles the deduction: its whole value for a month without pay, less
        the pay deducted that the TFR base never had.
    """
    found = terms.deduction
    if found is not None and found.amount is not None:
        return found.in_kind - found.outside_tfr
    rules = _rules(terms)
    divisor = None if rules is None else DAILY_DIVISORS.get(rules.daily_divisor_method)
    if divisor is None or event.working_days is None:
        return Decimal(0)
    value = sum(in_kind(terms.pay_chain).values(), Decimal(0))
    return money(value * min(event.working_days / divisor, Decimal(1)))


def resolve_absence(event: AbsenceEvent, terms: HourlyTerms) -> AbsenceQuota:
    """Return the CCNL deduction of an absence without ``hourly_rate``.

    The event is rejected (``reject_underived``) when the absence rule is
    not verified, the absence is not of the units the rule deducts, or the
    hourly base cannot be derived.

    Returns:
        The deduction and what it is computed from.
    """
    day = event.event_date
    rules = verified_rules(terms, day)
    if isinstance(rules, str):
        reject_underived(_FIELD, _FEATURE, day, rules, _WHOLE_MONTH)
    units = _units(event, terms, rules)
    if isinstance(units, str | Unstated):
        reject_underived(_FIELD, _FEATURE, day, units, _WHOLE_MONTH)
    count, days = units
    base = terms.base(day, _FIELD, _FEATURE).without(in_kind(terms.chain))
    if days is None:
        return AbsenceQuota(
            money(count * base.rate),
            base.rate,
            rules.daily_divisor_method,
            base.divisor,
            count,
            base,
        )
    amount = money(count * base.monthly / days)
    # The event deducts hours x rate: this rate deducts the days' amount.
    rate = count * base.monthly / (days * event.hours)
    return AbsenceQuota(amount, rate, rules.daily_divisor_method, days, count, base)


def absence_decision(
    quota: AbsenceQuota, terms: HourlyTerms, gross: Decimal
) -> CalculationDecision:
    """Return the decision of an absence deducted at the CCNL quota.

    Args:
        quota: The deduction.
        terms: The hourly terms of the run.
        gross: Amount the event posts, negative.

    Returns:
        An ``absence`` decision citing the CCNL absence rule.
    """
    rules = _rules(terms)
    record = None if rules is None else rules.provenance
    return CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=ABSENCE_QUOTA_APPLIED,
        rule=terms.rule_of(RULE_PATH),
        rule_version=terms.version,
        inputs={
            "daily_divisor_method": quota.method.value,
            "quota_divisor": quota.divisor,
            "units": quota.units,
            **quota.base.inputs(),
            "hourly_base_rule": terms.rule_of(BASE_PATH),
        },
        source=None if record is None else record.location,
        amount=gross,
    )


def paid_share_of(event: AbsenceEvent, terms: HourlyTerms) -> Decimal:
    """Return the share of the pay of ``event`` the CCNL makes the employer pay.

    Returns:
        The share of its reason (``AbsenceRules.paid_reasons``), zero for an
        absence the CCNL does not pay.
    """
    rules = _rules(terms)
    paid = () if rules is None else rules.paid_reasons
    return paid_share(paid, event.reason, event.event_date)


def unpaid_part(event: AbsenceEvent, terms: HourlyTerms, rate: Decimal) -> AbsenceEvent:
    """Return ``event`` deducting ``rate`` less the share the CCNL pays.

    Returns:
        The event with its hourly deduction at ``rate`` times one less the
        share of its reason (``AbsenceRules.paid_reasons``), ``rate`` itself
        for an absence the CCNL does not pay.
    """
    return replace(event, hourly_rate=rate * (1 - paid_share_of(event, terms)))
