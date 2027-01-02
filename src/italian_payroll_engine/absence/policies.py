"""Deduction of an unpaid absence at the quota of the CCNL absence rule.

An absence without ``hourly_rate`` is deducted at the quota the CCNL absence
rule (``work_rules.absence_rules``) sets, from the monthly pay elements of
its hourly base (:mod:`~italian_payroll_engine.working_time.hourly.policies`), or from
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

An absence of hours (no ``working_days``) under another daily rule deducts the
hourly quota, ``monthly / hourly divisor`` for each, and the hours of one date no
more than its daily quota (:mod:`~italian_payroll_engine.absence.hour.rules`), unless a
clause prices each hour lost
(:class:`~italian_payroll_engine.absence.models.HoursMethod`).

A verified ``unpaid_day`` clause can price whole working days without
changing the shared daily quota. Otherwise the engine derives a day only
when the absence rule is ``verified``: a rule
taken by analogy (``derived``, the metalmeccanici read the 1/26 of a
festività falling on a Sunday) leaves its rate to the caller, and its hours
deduct the hourly quota alone (:func:`applied_rules`).  Not derived either: the
days of a vertical part time, fewer than those the divisor counts, and the hours
of a file that refuses them.  Every refusal names its reason.

The day of a horizontal part-timer is the same share of the month, of the pay at
his hours (:mod:`~italian_payroll_engine.absence.part_time.rules`).  A benefit in kind
is no
cash of the run: the deduction leaves it out
(:mod:`~italian_payroll_engine.absence.tfr.rules`).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.day.rules import day_method, day_units, unpaid_day
from italian_payroll_engine.absence.hour.rules import (
    beyond_its_dates,
    days_deducted,
    mean_share,
    over_an_even_day,
)
from italian_payroll_engine.absence.models import DailyDivisorMethod, UnpaidDayMethod
from italian_payroll_engine.absence.unit.rules import DAILY_DIVISORS, absent_units
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.components.rules import (
    SENIORITY,
    in_kind,
    individual,
)
from italian_payroll_engine.working_time.hourly.validators import (
    Unstated,
    reject_underived,
)
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.absence.models import AbsenceRules, UnpaidDay
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "FEATURE",
    "FIELD",
    "RULE_PATH",
    "AbsenceQuota",
    "applied_rules",
    "day_base",
    "day_limit",
    "declared_day_rules",
    "pay_divided",
    "resolve_absence",
    "stated_rules",
    "verified_rules",
]

#: Path of the absence rule in a CCNL file.
RULE_PATH = "work_rules.absence_rules"
FEATURE = "absence"
_WHOLE_MONTH = (
    "For a month without any work or pay state no_pay_due=True and every calendar "
    "day of the employed month, also a Saturday not worked on the 1st."
)
FIELD = "AbsenceEvent.hourly_rate"
_WEEK_DAYS = 5
_WEEKS_PER_MONTH = Decimal(52) / Decimal(12)
#: Days of a week a daily divisor does not count.
_RESTS = {DailyDivisorMethod.BY_22: 2, DailyDivisorMethod.BY_30: 0}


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
        held_to: Daily quotas an absence of hours is held to, when its hours
            would deduct more.
        day_clause: Independent whole-day rule and the pay it divides, when used.
        declared_reading: Whether the whole-day quota is a declared reading.
    """

    amount: Decimal
    hourly_rate: Decimal
    method: DailyDivisorMethod
    divisor: Decimal
    units: Decimal
    base: HourlyBase
    held_to: Decimal | None = None
    day_clause: tuple[UnpaidDay, Decimal] | None = None
    declared_reading: bool = False


def stated_rules(terms: HourlyTerms) -> AbsenceRules | None:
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
    rules = stated_rules(terms)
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


def declared_day_rules(event: AbsenceEvent, terms: HourlyTerms) -> AbsenceRules | None:
    """Select the opted-in derived rule for a whole day.

    Returns:
        The rule, or ``None`` for an hours-only event or a rule that is not
        a declared thirtieth, including when a verified clause supersedes it.
    """
    rules = stated_rules(terms)
    if event.working_days is None or rules is None or not rules.declared_reading:
        return None
    if rules.declared_day_provenance is not None:
        rules = rules.model_copy(
            update={
                "daily_divisor_method": DailyDivisorMethod.BY_30,
                "provenance": rules.declared_day_provenance,
            }
        )
    if (
        rules.daily_divisor_method is not DailyDivisorMethod.BY_30
        or rules.provenance is None
        or rules.provenance.status is not ProvenanceStatus.DERIVED
        or unpaid_day(event, rules, terms.roles) is not None
    ):
        return None
    return rules


def applied_rules(event: AbsenceEvent, terms: HourlyTerms) -> AbsenceRules | str:
    """Return the absence rule ``event`` is deducted by, or why there is none.

    Returns:
        The verified rule or the declared reading for a whole day.
        For an absence of hours under a rule that is not verified,
        the same rule by the hour: its hours need the hourly quota alone, and
        its day stays out.  The reason when the rule cannot be applied.
    """
    rules = stated_rules(terms)
    clause = unpaid_day(event, rules, terms.roles)
    if rules is not None and clause is not None:
        return rules.model_copy(
            update={
                "daily_divisor_method": day_method(clause, terms.full_time_week_days),
                "daily_hours": event.hours / present(event.working_days),
            }
        )
    declared = declared_day_rules(event, terms)
    if declared is not None:
        return declared
    verified = verified_rules(terms, event.event_date)
    if rules is None or event.working_days is not None or not isinstance(verified, str):
        return verified
    week = terms.full_time_weekly_hours
    if week is None:
        month = terms.base(event.event_date, FIELD, FEATURE).divisor
        week = month / _WEEKS_PER_MONTH
    return rules.model_copy(
        update={
            "daily_divisor_method": DailyDivisorMethod.BY_HOURLY,
            "daily_hours": week / (terms.full_time_week_days or _WEEK_DAYS),
        }
    )


def _own_base(event: AbsenceEvent, rules: AbsenceRules) -> tuple[str, ...] | None:
    """Return what the base of the absence rule leaves out for ``event``.

    Returns:
        ``AbsenceRules.base_excluded``; ``None``, the hourly base, for a
        reason whose clause names that pay.
    """
    named = any(r.hourly_base and r.reason == event.reason for r in rules.reasons)
    return None if named else rules.base_excluded


def _whole_individual_pay(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules
) -> tuple[str, ...] | None:
    """Return the elements of a reason whose clause names the individual pay.

    Returns:
        The codes of all those of the worker; ``None`` for the general rule.
    """
    chain = terms.chain
    if chain is None or not any(
        r.individual_pay and r.reason == event.reason for r in rules.reasons
    ):
        return None
    return tuple(code for code, _ in individual(chain)) or None


def pay_divided(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules
) -> HourlyBase:
    """Return the monthly pay ``event`` divides.

    Returns:
        The elements ``AbsenceRules.base_excluded`` leaves, those of the
        hourly base without it, plus any service-prorated allowances;
        never the allowances paid in kind.
    """
    day, excluded = event.event_date, _own_base(event, rules)
    method = None if excluded is None else HourlyBaseMethod.GROSS_INCL_ALLOWANCES
    base = terms.base(
        day,
        FIELD,
        FEATURE,
        method,
        excluded=excluded,
        individual_codes=_whole_individual_pay(event, terms, rules),
    )
    prorated = rules.service_prorated_allowances
    if prorated:
        base = base.without(prorated)
        for allowance, value in present(terms.chain).allowances:
            if allowance.code in prorated:
                base = base.plus(allowance.code, value)
    return base.without(in_kind(terms.chain))


def _declared_base(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules
) -> HourlyBase:
    """Use monthly cash pay, without needing a contractual hourly base.

    Returns:
        The monthly pay and the effective hourly equivalent for this event.
    """
    chain = present(terms.chain)
    excluded = rules.base_excluded or ()
    parts = [("base_salary", chain.base)]
    if SENIORITY not in excluded:
        parts.append((SENIORITY, chain.seniority))
    parts.extend(
        (a.code, value)
        for a, value in chain.allowances
        if a.absence_relevant and not a.in_kind and a.code not in excluded
    )
    monthly = sum((value for _, value in parts), Decimal(0))
    hours = (
        DAILY_DIVISORS[DailyDivisorMethod.BY_30]
        * event.hours
        / present(event.working_days)
    )
    return HourlyBase(
        monthly / hours,
        monthly,
        hours,
        HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
        tuple(parts),
    )


def day_base(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules
) -> HourlyBase:
    """Return the monthly pay a whole day of ``event`` divides.

    Returns:
        The pay an absence divides, of a whole month at the hours of the worker
        for a part-timer; in a month whose hours change, those of the dates the
        terms are of, the mean of the two sides for an absence across the change.
    """
    if terms.part_time or terms.hours_changes:
        terms = replace(terms, chain=terms.month_chain)
    if declared_day_rules(event, terms) == rules:
        return _declared_base(event, terms, rules)
    return pay_divided(event, terms, rules)


def resolve_absence(event: AbsenceEvent, terms: HourlyTerms) -> AbsenceQuota:
    """Return the CCNL deduction of an absence without ``hourly_rate``.

    The event is rejected (``reject_underived``) when no rule applies to it
    (:func:`applied_rules`), it is not of the units the rule deducts, or the
    hourly base cannot be derived.

    Returns:
        The deduction and what it is computed from.
    """
    day = event.event_date
    rules = applied_rules(event, terms)
    if isinstance(rules, str):
        reject_underived(FIELD, FEATURE, day, rules, _WHOLE_MONTH)
    clause = unpaid_day(event, rules, terms.roles)
    if clause is not None:
        return _unpaid_day_quota(event, terms, rules, clause)
    units = absent_units(event, terms, rules)
    if isinstance(units, str | Unstated):
        reject_underived(FIELD, FEATURE, day, units, _WHOLE_MONTH)
    count, days = units
    whole = event.working_days is not None and days is not None
    base = (day_base if whole else pay_divided)(event, terms, rules)
    if days is None:
        return _by_the_hour(event, terms, rules, base)
    amount = money(count * base.monthly / days)
    # The event deducts hours x rate: this rate deducts the days' amount.
    rate = count * base.monthly / (days * event.hours)
    return AbsenceQuota(
        amount,
        rate,
        rules.daily_divisor_method,
        days,
        count,
        base,
        declared_reading=declared_day_rules(event, terms) == rules,
    )


def _unpaid_day_quota(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules, clause: UnpaidDay
) -> AbsenceQuota:
    """Price a whole working day under its independent clause.

    Returns:
        The withholding and the basis cited by its decision.
    """
    if clause.base_excluded is not None:
        rules = rules.model_copy(update={"base_excluded": clause.base_excluded})
    choose_base = pay_divided if clause.method is UnpaidDayMethod.HOURS else day_base
    base = choose_base(event, terms, rules)
    units = day_units(event, terms, clause, base.monthly)
    if isinstance(units, str | Unstated):
        reject_underived(FIELD, FEATURE, event.event_date, units, _WHOLE_MONTH)
    count, divisor, pay = units
    withholding = count * pay * clause.multiplier / divisor
    return AbsenceQuota(
        money(withholding),
        withholding / event.hours,
        rules.daily_divisor_method,
        divisor,
        count,
        base,
        day_clause=(clause, pay),
    )


def day_limit(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules
) -> Decimal | None:
    """Return the daily quota the hours of one date are held to.

    Args:
        event: An absence of hours.
        terms: The hourly terms of the run.
        rules: The rule it is deducted by.

    Returns:
        The quota of a day (:func:`day_base`); ``None`` for a clause that prices
        each hour, no daily divisor, more hours than the dates hold, and a
        vertical part time, stated or shown.
    """
    divisor = DAILY_DIVISORS.get(rules.daily_divisor_method)
    each = rules.hours is not None and rules.hours.each_hour(event.reason)
    if divisor is None or each or beyond_its_dates(event):
        return None
    share = mean_share(event, terms)
    part_time = share < 1 if terms.hours_changes else terms.part_time
    if part_time and (terms.vertical or over_an_even_day(event, terms, share)):
        return None
    return day_base(event, terms, rules).monthly / divisor


def _by_the_hour(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules, base: HourlyBase
) -> AbsenceQuota:
    """Return the deduction of an absence at the hourly quota.

    Returns:
        Each hour at the rate of ``base``, the hours of one date at most at its
        daily quota.
    """
    method, hours = rules.daily_divisor_method, event.hours
    day = day_limit(event, terms, rules)
    days = (
        None
        if day is None
        else days_deducted(
            event,
            terms.absences or (event,),
            day / base.rate,
            _RESTS.get(method, 1),
            terms,
        )
    )
    if day is None or days is None:
        amount, rate = money(hours * base.rate), base.rate
    else:
        amount, rate = money(days * day), days * day / hours
    return AbsenceQuota(amount, rate, method, base.divisor, hours, base, days)
