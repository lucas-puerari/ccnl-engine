"""Deduction of an unpaid absence at the quota of the CCNL absence rule.

An absence without ``hourly_rate`` is deducted at the quota the CCNL absence
rule (``work_rules.absence_rules``) sets, from the monthly pay elements of
its hourly base (:mod:`~ccnl_engine.working_time.hourly.policies`), or from
those its own clause names (``base_excluded``):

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
  mensile / ore lavorative del mese", the hours of a full day each); an
  absence of hours (a late arrival) at ``monthly`` over the hours of the
  full-time schedule in the month, also for a part-time worker.

The engine derives it only when the absence rule is ``verified``: a rule
taken by analogy (``derived``, the metalmeccanici read the 1/26 of a
festività falling on a Sunday) leaves the rate to the caller.  Not derived
either: an absence of hours under another daily rule, unless the rule deducts
it at the hourly quota (``hours_at_hourly_quota``), and the days of a vertical
part time, fewer than those the divisor counts.  Every refusal names its reason.

The day of a horizontal part-timer is the same share of the month, of the pay at
his hours (:mod:`~ccnl_engine.absence.part_time.rules`).

A benefit in kind of the global pay is not cash the run paid: the deduction
leaves it out, and the days without pay take its value off the TFR base
(:mod:`~ccnl_engine.absence.tfr.rules`).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.paid import paid_share
from ccnl_engine.absence.unit.rules import absent_units
from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.provenance.source.rule.models import ProvenanceStatus
from ccnl_engine.working_time.hourly.components import in_kind
from ccnl_engine.working_time.hourly.policies import BASE_PATH
from ccnl_engine.working_time.hourly.validators import Unstated, reject_underived
from ccnl_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.inputs import AbsenceEvent
    from ccnl_engine.absence.models import AbsenceRules, DailyDivisorMethod
    from ccnl_engine.working_time.hourly.policies import HourlyBase, HourlyTerms

__all__ = [
    "ABSENCE_QUOTA_APPLIED",
    "RULE_PATH",
    "AbsenceQuota",
    "absence_decision",
    "day_base",
    "deducted_reason_path",
    "paid_share_of",
    "resolve_absence",
    "unpaid_part",
    "verified_rules",
]

#: Reason of the decision of an absence deducted at the CCNL quota.
ABSENCE_QUOTA_APPLIED = "ccnl_absence_quota_applied"
#: Path of the absence rule in a CCNL file.
RULE_PATH = "work_rules.absence_rules"
#: Path of the pay an absence divides, when its clause names it.
_OWN_BASE = f"{RULE_PATH}.base_excluded"
_FEATURE = "absence"
_WHOLE_MONTH = (
    "For a month without any work or pay state no_pay_due=True and every calendar "
    "day of the employed month, also a Saturday not worked on the 1st."
)
_FIELD = "AbsenceEvent.hourly_rate"


@dataclass(frozen=True)
class AbsenceQuota:
    """The deduction of an absence and what it is computed from.

    Attributes:
        amount: Amount deducted, positive, rounded to the cent.
        hourly_rate: Rate per absent hour that deducts ``amount``.
        method: Method of the CCNL absence rule.
        divisor: Hours or days of one monthly pay, as ``units``.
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


def _pay_divided(day: date, terms: HourlyTerms, rules: AbsenceRules) -> HourlyBase:
    """Return the monthly pay an absence on ``day`` divides.

    Returns:
        The elements ``AbsenceRules.base_excluded`` leaves, those of the
        hourly base without it; never the allowances paid in kind.
    """
    excluded = rules.base_excluded
    method = None if excluded is None else HourlyBaseMethod.GROSS_INCL_ALLOWANCES
    base = terms.base(day, _FIELD, _FEATURE, method, excluded=excluded)
    return base.without(in_kind(terms.chain))


def day_base(day: date, terms: HourlyTerms, rules: AbsenceRules) -> HourlyBase:
    """Return the monthly pay a whole day of absence on ``day`` divides.

    Returns:
        The pay an absence divides, of a whole month at the hours of the worker
        for a part-timer.
    """
    if terms.part_time:
        terms = replace(terms, chain=terms.month_chain)
    return _pay_divided(day, terms, rules)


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
    units = absent_units(event, terms, rules)
    if isinstance(units, str | Unstated):
        reject_underived(_FIELD, _FEATURE, day, units, _WHOLE_MONTH)
    count, days = units
    whole = event.working_days is not None and days is not None
    base = (day_base if whole else _pay_divided)(day, terms, rules)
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
    own_base = rules is not None and rules.base_excluded is not None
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
            "hourly_base_rule": terms.rule_of(_OWN_BASE if own_base else BASE_PATH),
        },
        source=None if record is None else record.location,
        amount=gross,
    )


def paid_share_of(event: AbsenceEvent, terms: HourlyTerms) -> Decimal:
    """Return the share of the pay of ``event`` the CCNL makes the employer pay.

    Returns:
        The share of its reason (``AbsenceRules.reasons``), zero for an
        absence the CCNL does not pay; a share of some elements alone, as
        the part of the whole pay the absence deducts.
    """
    rules, day = _rules(terms), event.event_date
    paid = None if rules is None else paid_share(rules.reasons, event.reason, day)
    if rules is None or paid is None:
        return Decimal(0)
    if paid.base is None:
        return paid.share
    part = terms.base(day, _FIELD, _FEATURE, paid.base)
    return paid.share * part.monthly / _pay_divided(day, terms, rules).monthly


def deducted_reason_path(event: AbsenceEvent, terms: HourlyTerms) -> tuple[str, ...]:
    """Return the path of an absence deducted although it states its reason.

    A CCNL that pays the absences of a reason in full, which no
    ``AbsenceRules.reasons`` can say yet, declares the path as a limitation
    (Comparto Sanità art. 44 c. 4: the sickness of a child).

    Returns:
        ``<ccnl_id>/<reason>_deducted`` for a stated reason without a share
        of its own; nothing for the other absences.
    """
    if terms.ccnl is None or event.reason is None or paid_share_of(event, terms):
        return ()
    return (f"{terms.ccnl.meta.ccnl_id}/{event.reason}_deducted",)


def unpaid_part(event: AbsenceEvent, terms: HourlyTerms, rate: Decimal) -> AbsenceEvent:
    """Return ``event`` deducting ``rate`` less the share the CCNL pays.

    Returns:
        The event with its hourly deduction at ``rate`` times one less the
        share of its reason (``AbsenceRules.reasons``), ``rate`` itself
        for an absence the CCNL does not pay.
    """
    return replace(event, hourly_rate=rate * (1 - paid_share_of(event, terms)))
